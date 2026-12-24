/* світло за курсором, відблиски на кнопках, срібні іскри */
(()=>{const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,fine=matchMedia('(hover:hover) and (pointer:fine)').matches;if(calm)return;
const cv=document.createElement('canvas');cv.id='fx-cv';cv.setAttribute('aria-hidden','true');const c=cv.getContext('2d');let P=[],on=false,dpr=1;
const top=()=>{const d=$('#dlg'),h=d.open?d:document.body;if(cv.parentNode!==h)h.append(cv);if(lamp&&lamp.parentNode!==h)h.append(lamp)};
const size=()=>{dpr=Math.min(devicePixelRatio||1,2);cv.width=innerWidth*dpr;cv.height=innerHeight*dpr};
let lamp=null;if(fine){lamp=document.createElement('div');lamp.id='lamp';lamp.setAttribute('aria-hidden','true')}
document.body.append(cv);size();addEventListener('resize',size);
function star(x,y,r,a){c.globalAlpha=a;const g=c.createRadialGradient(x,y,0,x,y,r*3);g.addColorStop(0,'#fff');g.addColorStop(.25,'rgba(225,230,250,.55)');g.addColorStop(1,'rgba(200,208,240,0)');c.fillStyle=g;c.fillRect(x-r*3,y-r*3,r*6,r*6);c.strokeStyle='#fff';c.lineWidth=.8;c.beginPath();c.moveTo(x-r*3.2,y);c.lineTo(x+r*3.2,y);c.moveTo(x,y-r*3.2);c.lineTo(x,y+r*3.2);c.stroke()}
function loop(){c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,innerWidth,innerHeight);P=P.filter(p=>(p.t+=1/60)<p.l);for(const p of P){p.x+=p.vx;p.y+=p.vy;p.vy+=p.g;p.vx*=.97;const k=p.t/p.l;star(p.x,p.y,p.r*(1-k*.6),Math.sin(Math.PI*Math.min(1,k*1.15+.12))*(.6+.4*Math.sin(p.t*26+p.x)))}c.globalAlpha=1;if(P.length)requestAnimationFrame(loop);else on=false}
const add=(x,y,n,v,o={})=>{for(let i=0;i<n&&P.length<140;i++){const a=Math.random()*6.283,s=v*(.3+Math.random()*.7);P.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s,g:o.g??.03,r:.7+Math.random()*(o.r??1.6),t:0,l:.45+Math.random()*(o.l??.6)})}if(!on&&P.length){on=true;requestAnimationFrame(loop)}};
let tx=innerWidth/2,ty=innerHeight/2,x=tx,y=ty,run=false,lx=0,ly=0;const B='.btn,.chip,.mic,.att,.burger,.tabs button,.pull';
const follow=()=>{x+=(tx-x)*.2;y+=(ty-y)*.2;lamp.style.transform=`translate3d(${x}px,${y}px,0)`;if(Math.abs(tx-x)+Math.abs(ty-y)>.3)requestAnimationFrame(follow);else run=false};
if(fine){document.addEventListener('pointermove',e=>{if(!e.clientX&&!e.clientY)return;top();tx=e.clientX;ty=e.clientY;lamp.style.opacity=1;if(!run){run=true;requestAnimationFrame(follow)}
const d=Math.hypot(tx-lx,ty-ly);if(d>46){lx=tx;ly=ty;add(tx,ty,1,.35,{r:.7,g:.012,l:.5})}
const b=e.target.closest?.(B+',.play');if(b){const f=b.matches('.play')?b.querySelector('.fr'):b,r=f.getBoundingClientRect(),px=(tx-r.left)/r.width,py=(ty-r.top)/r.height;f.style.setProperty('--mx',px*100+'%');f.style.setProperty('--my',py*100+'%');if(f!==b){f.style.setProperty('--ry',(px-.5)*11+'deg');f.style.setProperty('--rx',(.5-py)*9+'deg')}}},{passive:true});
document.addEventListener('pointerover',e=>{const b=e.target.closest?.(B);if(b&&!b.contains(e.relatedTarget)){const r=b.getBoundingClientRect();for(let i=0;i<5;i++)add(r.left+Math.random()*r.width,Math.random()<.5?r.top:r.bottom,1,.3,{g:-.004,r:1})}});
document.addEventListener('pointerout',e=>{const p=e.target.closest?.('.play');if(p&&!p.contains(e.relatedTarget)){const f=p.querySelector('.fr');f.style.removeProperty('--rx');f.style.removeProperty('--ry')}});
document.documentElement.addEventListener('pointerleave',()=>lamp.style.opacity=0)}
document.addEventListener('pointerdown',e=>{if(e.target.closest?.(B)){top();add(e.clientX,e.clientY,22,3.4,{r:1.9,l:.7})}});
$('#dlg').addEventListener('close',()=>{document.body.append(cv);if(lamp)document.body.append(lamp)})})();
