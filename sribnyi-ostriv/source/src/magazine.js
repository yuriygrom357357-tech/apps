/* --- журнал як паперове видання: обкладинка, розворот, гортання --- */
const MAG=(()=>{let k=0,busy=false,box=null;const L=()=>arts().slice(0,8);
const drop=t=>`<p class="dcap">${esc(t)}</p>`,par=a=>a.body.filter(t=>!t.startsWith('## ')&&!t.startsWith('- '));
const cover=()=>{const l=L(),g=l.find(a=>a.id==='ghostlight')||l[0];return `<div class="pg cover">${photo(g)}<div class="cv"><p class="cv-n">Срібний острів</p><p class="cv-s">Журнал про театр. Зима 2026/27</p><ul>${l.filter(a=>a!==g).slice(0,3).map(a=>`<li>${esc(a.title)}</li>`).join('')}</ul></div></div>`};
const left=i=>{const a=L()[i];return a?`<div class="pg pl">${photo(a)}<span class="no">${i*2+2}</span></div>`:back()};
const right=i=>{const a=L()[i];return a?`<div class="pg pr"><p class="ru">${esc(a.cat)}</p><h3>${esc(a.title)}</h3><p class="ld">${esc(a.lead)}</p>${drop(par(a)[0]||a.lead)}${par(a)[1]?`<p class="p2">${esc(par(a)[1])}</p>`:''}${a.facts?.[0]?`<p class="pq">${esc(a.facts[0])}</p>`:''}<a class="rd" href="${aref(a)}">Читати статтю</a><span class="no">${i*2+3}</span></div>`:back()};
const back=()=>`<div class="pg pr end"><div>${LOGO}<p class="ld">Далі буде. Нові статті з’являються після згоди редакції.</p></div></div>`;
const L_=i=>i?left(i-1):'<div class="pg none"></div>',R_=i=>i?right(i-1):cover();
const ctl=()=>{const n=L().length;const b=box.parentElement;b.querySelector('[data-a=mprev]').disabled=!k;b.querySelector('[data-a=mnext]').disabled=k>=n;b.querySelector('.mpos').textContent=k?`Розворот ${k} з ${n}`:'Обкладинка';box.classList.toggle('closed',!k)};
const still=()=>{box.innerHTML=`<div class="lf">${L_(k)}</div><div class="rt">${R_(k)}</div>`;ctl()};
function go(d){if(!box||busy)return;const n=L().length,t=k+d;if(t<0||t>n)return;const calm=matchMedia('(prefers-reduced-motion:reduce)').matches||innerWidth<=980;
if(calm){k=t;still();return}busy=true;const f=d>0;const a=f?k:t,b=f?t:k;
box.innerHTML=`<div class="lf">${L_(a)}</div><div class="rt">${R_(b)}</div><div class="leaf ${f?'fw':'bw'}"><div class="fc">${R_(a)}</div><div class="bc">${L_(b)}</div></div>`;k=t;ctl();
const lf=box.querySelector('.leaf');const end=()=>{if(!busy)return;busy=false;still()};lf.addEventListener('animationend',e=>e.target===lf&&end());setTimeout(end,1300)}
return{html:()=>`<div class="mag3" aria-label="Журнал, який можна гортати"><div class="book"></div><div class="mctl"><button class="btn out sm" data-a="mprev">Назад</button><span class="mpos" aria-live="polite"></span><button class="btn ink sm" data-a="mnext">Гортати далі</button></div></div>`,
init(){box=$('.book');busy=false;k=0;if(box){still();let x0=null;box.addEventListener('pointerdown',e=>x0=e.clientX);box.addEventListener('pointerup',e=>{if(x0===null)return;const d=e.clientX-x0;x0=null;if(Math.abs(d)>50)go(d<0?1:-1);else if(!e.target.closest('a')){const r=box.getBoundingClientRect();go(e.clientX>r.left+r.width/2||!k?1:-1)}})}},go}})();
/* --- майстерня --- */
let wt=null;
function craftPage(id){if(id){const a=db.articles.find(x=>x.id===id);return a&&a.sec==='craft'?V.journal(id):V.lost()}
const c=crafts(),q=['Усе',...new Set(c.map(a=>a.cat))],d=DAILY[Math.floor(Date.now()/864e5)%DAILY.length],src=db.articles.find(a=>a.id===d[2]&&!a.status&&!a.hidden);
return head(1)+`<section class="dark magp"><h1 class="h">Майстерня</h1><p class="lede">Для акторів, режисерів і всіх, хто працює за лаштунками. Техніки, вправи й досвід педагогів. Кожна стаття має джерела, тож можна копати глибше.</p>
<div class="g2 cr"><div class="box day"><p class="qk">Вправа дня</p><h2>${esc(d[0])}</h2><p>${esc(d[1])}</p>${src?`<p style="margin-top:16px"><a href="${aref(src)}">Звідки ця вправа</a></p>`:''}</div>
<div class="box warm"><p class="qk">Розігрів голосу, 4,5 хвилини</p><h2 class="wn">П’ять кроків перед виходом</h2><p class="wx">Натисніть «Почати» і робіть разом із таймером. Заболіло – зупиніться.</p><div class="wb"><i></i></div><div class="acts"><button class="btn sil sm" data-a="wgo">Почати</button><button class="btn out sm" data-a="wnext" disabled>Наступний крок</button><b class="wc" aria-hidden="true"></b></div></div></div>
<div class="filter" role="group" aria-label="Для кого">${q.map((x,i)=>`<button class="chip" data-a="cat" aria-pressed="${!i}">${esc(x)}</button>`).join('')}</div><div class="jl">${c.map(a=>`<article data-cat="${esc(a.cat)}"><a href="${aref(a)}">${photo(a)}<h2>${esc(a.title)}</h2></a><p>${esc(a.lead)}</p></article>`).join('')}</div></section>`}
const WU={i:-1,t:0,stop(){clearInterval(wt);wt=null},show(){const s=WARM[this.i];$('.wn').textContent=`${this.i+1}. ${s[0]}`;$('.wx').textContent=s[2];this.tick()},tick(){if(!$('.wn')){this.stop();return}const s=WARM[this.i];$('.wc').textContent=this.t+' с';$('.wb i').style.width=(1-this.t/s[1])*100+'%'},
step(){this.i++;if(this.i>=WARM.length){this.stop();this.i=-1;$('.wn').textContent='Готово. Гарної вистави!';$('.wx').textContent='Голос розігріто. Можна повторити будь-коли.';$('.wc').textContent='';$('.wb i').style.width='100%';$('[data-a=wgo]').textContent='Ще раз';$('[data-a=wnext]').disabled=true;return}this.t=WARM[this.i][1];this.show()},
go(){const b=$('[data-a=wgo]');if(wt){this.stop();b.textContent='Продовжити';return}if(this.i<0){this.step();$('[data-a=wnext]').disabled=false}b.textContent='Пауза';wt=setInterval(()=>{this.t--;if(this.t<=0)this.step();else this.tick()},1000)}};
document.addEventListener('click',e=>{const a=e.target.closest('[data-a]')?.dataset.a;if(a==='mnext')MAG.go(1);if(a==='mprev')MAG.go(-1);if(a==='wgo')WU.go();if(a==='wnext')WU.step()});
addEventListener('hashchange',()=>{WU.stop();WU.i=-1});
addEventListener('keydown',e=>{if(!$('.book')||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;if(e.key==='ArrowRight')MAG.go(1);if(e.key==='ArrowLeft')MAG.go(-1)});
/* --- пропозиції робота: файл на сервері, адміністратор приймає в «Узгодженні» --- */
let robo={state:'none',n:0};
async function fetchRobot(){try{const r=await fetch('robot/proposals.json?t='+Date.now());if(!r.ok)throw 0;const j=await r.json();const ok=(j.items||[]).filter(a=>a&&!offTopic(a)&&typeof a.id==='string'&&a.title&&a.lead&&Array.isArray(a.body)&&(a.sources||[]).every(s=>/^https?:/.test(s[1]))&&(!a.photo||(/^robot\/img\/[\w.-]+$/.test(a.photo.src||'')&&/^https:/.test(a.photo.url||'')))).map(a=>({...a,by:'robot',status:'wait',fresh:1}));const fl=(j.films||[]).filter(okFilm).map(f=>({...f,by:'robot',status:'wait'}));const n=mergeNew(ok)+mergeFilms(fl);robo={state:'ok',n,updated:j.updated};if(n){save();if(location.hash.startsWith('#/cabinet'))route()}}catch(e){robo={state:'off',n:0}}}
