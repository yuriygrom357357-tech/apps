const FS=`precision highp float;uniform vec2 R;uniform float T,O;uniform vec2 M;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=0.,w=.5;for(int i=0;i<4;i++){a+=w*n(p);p*=2.1;w*=.5;}return a;}
float isl(float x){float b=.085*exp(-pow((x+.02)/.2,2.))+.05*exp(-pow((x-.17)/.09,2.))-.012;
 float t=.0;for(int i=0;i<7;i++){float c=-.17+float(i)*.052+.012*sin(float(i)*9.);float w=.0075+.003*sin(float(i)*4.);float H=.05+.028*sin(float(i)*7.3);t=max(t,H*pow(max(0.,1.-abs(x-c)/w),.45));}
 return b+t*step(.006,b)*smoothstep(.2,.1,abs(x))+.006*n(vec2(x*160.,1.))*step(.0,b);}
vec3 scene(vec2 p,float asp){float hz=.50;float x=(p.x-.5)*asp;vec2 mo=vec2(M.x*.02,.735+M.y*.01);float d=length(vec2(x,p.y)-mo);
 vec3 sky=mix(vec3(.105,.140,.245),vec3(.010,.014,.036),smoothstep(hz,1.,p.y));float cl=fb(vec2(x*2.2+T*.012,p.y*6.));
 vec3 c;if(p.y>hz){c=sky+vec3(.55,.55,.66)*exp(-d*5.)*.55+cl*.10*vec3(.78,.8,.95)*exp(-d*1.6);
 float s=h(floor(p*R/2.5));c+=step(.9985,s)*(.35+.4*sin(T*.7+s*900.))*smoothstep(.45,.8,p.y);
 float disc=smoothstep(.0745,.0725,d);float crater=fb((vec2(x,p.y)-mo)*28.);c=mix(c,vec3(.95,.955,1.)*(.78+.3*crater),disc);
 float I=isl(x);if(p.y<hz+I){c=vec3(.012,.012,.02)+.05*vec3(.6,.6,.8)*smoothstep(.02,.0,hz+I-p.y);
 float wx=abs(fract((x+.004)*34.)-.5);float wy=p.y-hz-.028;c+=vec3(1.,.74,.36)*smoothstep(.115,.075,wx)*step(abs(x-.004),.062)*smoothstep(0.,.002,wy)*smoothstep(.019-wx*.05,.016-wx*.05,wy)*.85;}}
 else{float dep=(hz-p.y)/hz;float per=1./(dep+.05);float w=n(vec2(x*per*7.,per*26.+T*.55))*.6+n(vec2(x*per*19.-T*.2,per*70.+T*.9))*.4;
 c=mix(vec3(.060,.085,.155),vec3(.007,.009,.022),pow(dep,.55));float spread=.05+dep*.26;float g=exp(-pow((x-M.x*.03)/spread,2.));c+=vec3(.86,.87,1.)*g*smoothstep(.52,.80,w)*(1.05-.45*dep);c+=vec3(.5,.52,.62)*g*.10;
 float r=isl(x+(w-.5)*.03);float rf=smoothstep(r*.8,r*.2,(hz-p.y));c=mix(c,vec3(.012,.012,.022),rf*.75);
 c+=vec3(1.,.7,.34)*exp(-pow((x-.004)/.05,2.))*exp(-pow((hz-p.y-.035)/.03,2.))*smoothstep(.45,.8,w)*.5;}
 return c;}
vec4 cur(vec2 p,float asp){float s=p.x<.5?p.x:1.-p.x;float nar=min(1.,asp/1.5);float o=O;float wide=mix(.52,mix(.075,.15,nar),o);
 float tie=mix(0.,1.,o);float y=p.y;float sw=y>.36?pow((y-.36)/.64,1.7)*.16*nar:-.012+.05*pow((.36-y)/.36,1.2)*nar;float e=wide+tie*sw+.004*sin(y*9.+T*.8)*(1.-o*.6);
 if(s>e)return vec4(0.);float u=s/e;float k=6.5;float ph=u*k*6.2831*.5+sin(y*3.+u*4.)*.35*o+sin(T*.5+y*2.)*.07;
 float f=.5+.5*sin(ph*2.);float f2=.5+.5*sin(ph*4.7+1.3);float sh=.09+.44*pow(f,1.5)+.13*f2*f;float rim=pow(1.-f,8.)*.07;
 vec3 v=vec3(.335,.026,.066)*(.05+sh*1.02)+vec3(.46,.085,.125)*(pow(f,7.)*.17+rim);v*=.9+.2*n(p*R*vec2(.5,.12));v*=.42+.75*smoothstep(-.1,.75,1.-abs(y-.52));
 v+=(h(p*R)-.5)*.018;v*=mix(1.,.62,smoothstep(.75,1.,u)*o);float b=smoothstep(.0105,.0085,abs(y-.36-.02*u))*o;v=mix(v,vec3(.70,.71,.79)*(.30+.6*f)*(.8+.2*sin(y*R.y*.9+u*60.)),b);
 float a=smoothstep(e,e-.002,s);return vec4(v,a);}
void main(){vec2 p=gl_FragCoord.xy/R;float asp=R.x/R.y;vec3 c=scene(p,asp);c*=mix(.25,1.,smoothstep(0.,.8,O));vec4 k=cur(p,asp);
 float s=p.x<.5?p.x:1.-p.x;c*=smoothstep(-.05,.35,s-.02);c=mix(c,k.rgb,k.a);
 float vb=.835+.026*abs(sin(p.x*3.14159*(asp>1.?5.:3.)));if(p.y>vb){float q=(p.y-vb);float f=.5+.5*sin(p.x*asp*95.+sin(p.x*31.)*2.);vec3 v=vec3(.30,.022,.057)*(.13+.58*f*f)*(.55+.45*smoothstep(.0,.05,q)+.25*smoothstep(.06,.0,q));v=mix(v,vec3(.72,.73,.82),smoothstep(.0055,.0035,q)*(.5+.5*f));c=v;}
 else c*=mix(.5,1.,smoothstep(0.,.05,vb-p.y));
 c*=1.-.28*pow(length((p-.5)*vec2(1.,.9))*1.35,3.);gl_FragColor=vec4(pow(c,vec3(.88)),1.);}`;
function curtain(cv){const g=cv.getContext('webgl',{antialias:false,preserveDrawingBuffer:true});if(!g){cv.parentElement.classList.add('nogl');return{toggle(){},stop(){}}}
const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(o));return o};
const P=g.createProgram();g.attachShader(P,sh(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}'));g.attachShader(P,sh(g.FRAGMENT_SHADER,FS));g.linkProgram(P);g.useProgram(P);
g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
const L=k=>g.getUniformLocation(P,k),uR=L('R'),uT=L('T'),uO=L('O'),uM=L('M');const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
let open=calm?1:0,target=1,mx=0,my=0,tx=0,ty=0,raf=0,last=0,vis=true,dead=false,t0=performance.now();
const size=()=>{const r=cv.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,1.5)*(innerWidth>1500?.75:1);cv.width=Math.max(2,r.width*d|0);cv.height=Math.max(2,r.height*d|0);g.viewport(0,0,cv.width,cv.height)};
const draw=t=>{g.uniform2f(uR,cv.width,cv.height);g.uniform1f(uT,(t-t0)/1000);const e=open<.5?4*open**3:1-(-2*open+2)**3/2;g.uniform1f(uO,e);g.uniform2f(uM,mx,my);g.drawArrays(g.TRIANGLES,0,3)};
const loop=t=>{if(dead||!cv.isConnected)return;raf=requestAnimationFrame(loop);if(!vis||t-last<30)return;const dt=Math.min(.08,(t-last)/1000);last=t;
 open+=Math.sign(target-open)*Math.min(Math.abs(target-open),dt/3.4);mx+=(tx-mx)*.05;my+=(ty-my)*.05;draw(t)};
size();draw(t0);new ResizeObserver(()=>{size();draw(performance.now())}).observe(cv);new IntersectionObserver(e=>vis=e[0].isIntersecting).observe(cv);
if(!calm){cv.parentElement.addEventListener('pointermove',e=>{tx=e.clientX/innerWidth*2-1;ty=1-e.clientY/innerHeight*2});raf=requestAnimationFrame(loop)}
return{toggle(){target=target?0:1;if(calm){open=target;draw(performance.now())}return target},stop(){dead=true;cancelAnimationFrame(raf)}}}
