const FS=`precision highp float;uniform vec2 R;uniform float T,O;uniform vec2 M;uniform sampler2D B;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=0.,w=.5;for(int i=0;i<4;i++){a+=w*n(p);p*=2.1;w*=.5;}return a;}
vec2 mp(vec2 p,float asp){float nar=smoothstep(1.35,.6,asp);float wl=mix(.175,.395,nar),k=mix(.84,.45,nar);float vw=asp/1.6/k;if(asp>1.6)vw=min(vw,1.36);
 float sx=(p.x-.5)*vw;float ky=vw*1.6/asp;float v=.215+(p.y-wl)*ky;float t=.215+(.80-wl)*ky;float lo=.215-wl*ky;
 if(v>.72&&t>.94){float a=wl+(.72-.215)/ky;v=.72+(p.y-a)/(.86-a)*.25;}if(lo<0.&&v<.2){float a=wl-.015/ky;v=.2*p.y/a;}
 float u=.5+sx+.004*M.x;u=abs(u);u=u>1.?2.-u:u;return vec2(u,clamp(v,.002,.998));}
vec3 scene(vec2 p,float asp){vec2 u=mp(p,asp);float out_=smoothstep(.19,.235,abs(u.x-.522));float wat=max(smoothstep(.218,.20,u.y),smoothstep(.404,.39,u.y)*out_);float dep=clamp((.404-u.y)/.404,0.,1.);
 float a=n(vec2(u.x*46.,u.y*150.+T*1.1)),b=n(vec2(u.x*110.-T*.5,u.y*330.+T*1.7));vec2 d=vec2((a-.5)*.022+(b-.5)*.008,(b-.5)*.010)*dep*wat;
 vec3 c=texture2D(B,clamp(u+d,.002,.998)).rgb;float g=smoothstep(.80,.93,b*.6+a*.45);c+=g*wat*dep*vec3(1.,.86,.72)*(.35+.9*exp(-pow((u.x-.5)/.12,2.)));
 float s=h(floor(p*R/2.5));c+=step(.9988,s)*(.4+.5*sin(T*1.1+s*900.))*smoothstep(.62,.9,u.y);
 float l=length((u-vec2(.5,.42))*vec2(1.6,1.));c+=vec3(1.,.62,.2)*exp(-l*22.)*(.20+.10*sin(T*2.3)+.05*sin(T*5.1));
 c*=mix(1.,.62,smoothstep(.70,.98,u.y));return c;}
vec4 cur(vec2 p,float asp){float s=p.x<.5?p.x:1.-p.x;float nar=min(1.,asp/1.5);float o=O;float wide=mix(.52,mix(.075,.15,nar),o);
 float tie=mix(0.,1.,o);float y=p.y;float sw=y>.36?pow((y-.36)/.64,1.7)*.16*nar:-.012+.05*pow((.36-y)/.36,1.2)*nar;float e=wide+tie*sw+.004*sin(y*9.+T*.8)*(1.-o*.6);
 if(s>e)return vec4(0.);float u=s/e;float k=6.5;float ph=u*k*6.2831*.5+sin(y*3.+u*4.)*.35*o+sin(T*.5+y*2.)*.07;
 float f=.5+.5*sin(ph*2.);float f2=.5+.5*sin(ph*4.7+1.3);float sh=.09+.44*pow(f,1.5)+.13*f2*f;float rim=pow(1.-f,8.)*.07;
 vec3 v=vec3(1.05,.015,.13)*sh*1.25+vec3(1.,.50,.58)*(pow(f,9.)*.42+rim);v*=.9+.2*n(p*R*vec2(.5,.12));v*=.55+.7*smoothstep(-.1,.75,1.-abs(y-.52));
 v+=(h(p*R)-.5)*.018;v*=mix(1.,.62,smoothstep(.75,1.,u)*o);float b=smoothstep(.0105,.0085,abs(y-.36-.02*u))*o;v=mix(v,vec3(.70,.71,.79)*(.30+.6*f)*(.8+.2*sin(y*R.y*.9+u*60.)),b);
 float a=smoothstep(e,e-.002,s);return vec4(v,a);}
void main(){vec2 p=gl_FragCoord.xy/R;float asp=R.x/R.y;vec3 c=scene(p,asp);c*=mix(.25,1.,smoothstep(0.,.8,O));vec4 k=cur(p,asp);
 float s=p.x<.5?p.x:1.-p.x;c*=smoothstep(-.05,.35,s-.02);c=mix(c,k.rgb,k.a);
 float vb=.835+.026*abs(sin(p.x*3.14159*(asp>1.?5.:3.)));if(p.y>vb){float q=(p.y-vb);float f=.5+.5*sin(p.x*asp*95.+sin(p.x*31.)*2.);vec3 v=vec3(1.,.015,.12)*(.10+.72*f*f)+vec3(1.,.5,.6)*pow(f,10.)*.30;v*=mix(1.,.42,smoothstep(.0,.05,q));v=mix(v,vec3(.72,.73,.82),smoothstep(.0055,.0035,q)*(.5+.5*f));c=v;}
 else c*=mix(.5,1.,smoothstep(0.,.05,vb-p.y));
 c*=1.-.20*pow(length((p-.5)*vec2(1.,.9))*1.35,3.);gl_FragColor=vec4(c,1.);}`;
function curtain(cv){const g=cv.getContext('webgl',{antialias:false,preserveDrawingBuffer:true});if(!g){cv.parentElement.classList.add('nogl');cv.parentElement.style.backgroundImage=`url(${HERO})`;return{toggle(){},stop(){}}}
const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(o));return o};
const P=g.createProgram();g.attachShader(P,sh(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}'));g.attachShader(P,sh(g.FRAGMENT_SHADER,FS));g.linkProgram(P);g.useProgram(P);
g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
const tx0=g.createTexture();g.bindTexture(g.TEXTURE_2D,tx0);g.texImage2D(g.TEXTURE_2D,0,g.RGB,1,1,0,g.RGB,g.UNSIGNED_BYTE,new Uint8Array([90,20,150]));for(const [k,v] of [[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,v);const im=new Image;im.onload=()=>{g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,im);draw(performance.now())};im.src=HERO;
const L=k=>g.getUniformLocation(P,k),uR=L('R'),uT=L('T'),uO=L('O'),uM=L('M');const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
let open=calm?1:0,target=1,mx=0,my=0,tx=0,ty=0,raf=0,last=0,vis=true,dead=false,t0=performance.now();
const size=()=>{const r=cv.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,1.5)*(innerWidth>1500?.75:1);cv.width=Math.max(2,r.width*d|0);cv.height=Math.max(2,r.height*d|0);g.viewport(0,0,cv.width,cv.height)};
const draw=t=>{g.uniform2f(uR,cv.width,cv.height);g.uniform1f(uT,(t-t0)/1000);const e=open<.5?4*open**3:1-(-2*open+2)**3/2;g.uniform1f(uO,e);g.uniform2f(uM,mx,my);g.drawArrays(g.TRIANGLES,0,3)};
const loop=t=>{if(dead||!cv.isConnected)return;raf=requestAnimationFrame(loop);if(!vis||t-last<30)return;const dt=Math.min(.08,(t-last)/1000);last=t;
 open+=Math.sign(target-open)*Math.min(Math.abs(target-open),dt/3.4);mx+=(tx-mx)*.05;my+=(ty-my)*.05;draw(t)};
size();draw(t0);new ResizeObserver(()=>{size();draw(performance.now())}).observe(cv);new IntersectionObserver(e=>vis=e[0].isIntersecting).observe(cv);
if(!calm){cv.parentElement.addEventListener('pointermove',e=>{tx=e.clientX/innerWidth*2-1;ty=1-e.clientY/innerHeight*2});raf=requestAnimationFrame(loop)}
return{toggle(){target=target?0:1;if(calm){open=target;draw(performance.now())}return target},stop(){dead=true;cancelAnimationFrame(raf)}}}
