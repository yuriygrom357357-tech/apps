/* --- дві мови: українська й англійська. Переклад накладається на готову сторінку, українські дані не змінюються --- */
const LKEY='sribnyi-ostriv-lang',CYR=/[а-яіїєґА-ЯІЇЄҐ]/,MISS=new Map();
let LANG=(()=>{const q=new URLSearchParams(location.search).get('lang');if(q==='en'||q==='uk')return q;try{return localStorage.getItem(LKEY)==='en'?'en':'uk'}catch(e){return 'uk'}})();
const nrm=s=>s.replace(/\s+/g,' ').trim(),MEN=['January','February','March','April','May','June','July','August','September','October','November','December'],DEN=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
const own=(o,k)=>o&&Object.prototype.hasOwnProperty.call(o,k)?o[k]:null;
function look(k){const d=typeof db==='object'&&db;let v=own(d&&d.en,k)??own(EN,k);if(v==null&&d)for(const a of [...d.articles,...(d.films||[])])if(a.en&&(v=own(a.en,k))!=null)break;return v}
/* шматки з датами й числами складаємо за правилами */
function rule(k){let m;
if(m=k.match(/^(\d{1,2}) ([а-яіїє]+)( \d{4})?$/)){const i=MON.indexOf(m[2]);if(i>=0)return m[1]+' '+MEN[i]+(m[3]||'')}
let i=MON.indexOf(k);if(i>=0)return MEN[i];i=DAY.indexOf(k.toLowerCase());if(i>=0)return DEN[i];
if(m=k.match(/^([а-яіїє’]+), (\d{1,2}:\d\d)$/)){i=DAY.indexOf(m[1]);if(i>=0)return DEN[i]+', '+m[2]}
if(m=k.match(/^(\d{1,2} [а-яіїє]+), ([а-яіїє’]+), (\d{1,2}:\d\d)$/)){const a=rule(m[1]);i=DAY.indexOf(m[2]);if(a&&i>=0)return DEN[i]+', '+a+', '+m[3]}
for(const [r,f] of ENR)if(m=k.match(r)){const v=typeof f==='function'?f(...m):k.replace(r,f);if(v&&!CYR.test(v))return v}
return null}
function trk(k){if(!CYR.test(k))return k;const v=look(k)??rule(k);if(v!=null)return v;
for(const sep of [' | ',', ','. ',': ']){if(!k.includes(sep))continue;const p=k.split(sep).map(x=>CYR.test(x)?look(x)??rule(x):x);if(p.every(x=>x!=null))return p.join(sep)}
const q=k.match(/^«(.+)»([.,]?)$/);if(q){const v=look(q[1]);if(v!=null)return '“'+v+'”'+q[2]}
return null}
const tr=s=>{if(LANG!=='en'||!CYR.test(s))return s;const k=nrm(s),v=trk(k);if(v==null){if(!MISS.has(k))MISS.set(k,location.hash);return s}return s.match(/^\s*/)[0]+v+s.match(/\s*$/)[0]};
const SKIP='.cab,.ebar,.lg,.lng,script,style,[data-noen]',INL=new Set(['B','I','EM','STRONG','BR','A','SUP','SMALL','SPAN']),ATT=['aria-label','title','placeholder','alt'];
function trEl(e){if(e.nodeType===3){if(CYR.test(e.data)&&!e.parentElement?.closest(SKIP)){let v=tr(e.data);if(v!==e.data){if(e.parentElement?.tagName==='OPTION')v=v.replace(/^(Sun|Mon|Tue|Wed|Thu|Fri|Sat)[a-z]*day, (\d+ [A-Z][a-z]{2})[a-z]*/,'$1, $2');e.data=v}}return}
if(e.nodeType!==1||e.closest(SKIP)||!CYR.test(e.outerHTML))return;
for(const a of ATT){const v=e.getAttribute(a);if(v&&CYR.test(v)){const n=tr(v);if(n!==v)e.setAttribute(a,n)}}
const c=[...e.childNodes];if(e.children.length&&c.some(x=>x.nodeType===3&&CYR.test(x.data))&&[...e.children].every(x=>INL.has(x.tagName)&&!x.children.length)){const k=nrm(e.innerHTML),v=look(k);if(v!=null){e.innerHTML=v;return}
/* розповіді, де імена стали посиланнями: шукаємо за чистим текстом */
const T=nrm(e.textContent),w=look(T);if(w!=null&&![...e.children].some(x=>x.tagName==='BR'||x.dataset.a)){let h=esc(w);for(const x of e.children)if(x.tagName==='A'){const n=trk(nrm(x.textContent));if(n)h=h.replace(esc(n),()=>{const y=x.cloneNode();y.textContent=n;return y.outerHTML})}e.innerHTML=h;return}
}
c.forEach(trEl)}
new MutationObserver(L=>{if(LANG!=='en')return;for(const m of L){if(m.type==='characterData')trEl(m.target);else if(m.type==='attributes'){const v=m.target.getAttribute(m.attributeName);if(v&&CYR.test(v)&&!m.target.closest(SKIP)){const n=tr(v);if(n!==v)m.target.setAttribute(m.attributeName,n)}}else m.addedNodes.forEach(n=>{if(n.isConnected)trEl(n)})}}).observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:ATT});
function meta(){document.documentElement.lang=LANG;$('.skip').textContent=LANG==='en'?'Skip to content':'До змісту';$('#dlg').setAttribute('aria-label',LANG==='en'?'Video viewer':'Перегляд відео');const t=LANG==='en'?'Playbill and tickets for the Sribnyi Ostriv (Silver Island) theatre in Kyiv. Comedies, tragicomedies, shows for children. A magazine about theatre.':'Афіша і квитки театру «Срібний острів» у Києві. Комедії, трагікомедії, вистави для дітей. Журнал про театр.';$('meta[name=description]').content=t;for(const l of ['uk','en']){let e=$(`link[hreflang=${l}]`);if(!e){e=document.createElement('link');e.rel='alternate';e.hreflang=l;document.head.append(e)}e.href=location.origin+location.pathname+(l==='en'?'?lang=en':'')}}
function setLang(l){LANG=l;try{localStorage.setItem(LKEY,l)}catch(e){}const u=new URL(location.href);l==='en'?u.searchParams.set('lang','en'):u.searchParams.delete('lang');try{history.replaceState(null,'',u)}catch(e){}meta();const y=scrollY;route();window.scrollTo(0,y);$(`.lng [data-id=${l}]`)?.focus({preventScroll:true})}
const lng=()=>`<span class="lng" role="group" aria-label="Мова сайту, language">${[['uk','УКР','Українська'],['en','ENG','English']].map(([k,t,n])=>`<button data-a="lang" data-id="${k}" lang="${k}" title="${n}" aria-label="${n}" aria-pressed="${LANG===k}">${t}</button>`).join('')}</span>`;
document.addEventListener('click',e=>{const b=e.target.closest('[data-a=lang]');if(b&&b.dataset.id!==LANG)setLang(b.dataset.id)});
meta();
