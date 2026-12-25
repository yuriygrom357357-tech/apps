import base64,io
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
F='node_modules/@fontsource/forum/files/forum-%s-400-normal.woff2';G='node_modules/@fontsource-variable/commissioner/files/commissioner-%s-wght-normal.woff2'
U={'cyrillic':'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116','latin':'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122'}
H='node_modules/@fontsource/great-vibes/files/great-vibes-%s-400-normal.woff2';I='node_modules/@fontsource/cormorant-infant/files/cormorant-infant-%s-600-italic.woff2'
css=''.join(f'@font-face{{font-family:"{n}";font-style:{"italic" if "Inf" in n else "normal"};font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{b(p%s)}) format("woff2");unicode-range:{u}}}' for n,w,p in(('Forum','400',F),('Commissioner','100 900',G),('Great Vibes','400',H),('Cormorant Infant','600',I)) for s,u in U.items())
css=css.replace(b(H%'cyrillic'),b('img/pen-cyr.woff')).replace('data:font/woff2;base64,'+b('img/pen-cyr.woff')+') format("woff2")','data:font/woff;base64,'+b('img/pen-cyr.woff')+') format("woff")')
ph='const PHOTOS={'+','.join(f"{k}:'data:image/jpeg;base64,{b('img/'+k+'.jpg')}'" for k in('leontovych','goldoni','hall'))+'};'
ph+='const POSTERS={'+','.join(f"{k}:'data:image/webp;base64,{b('img/'+k+'.webp')}'" for k in('aladdin','krykhitko','dulska','obman','ekzamen','kaidash'))+'};'
import json,os
_a=os.environ.get('ADMIN_JSON') or (open('admin.json').read() if os.path.exists('admin.json') else '{}')
adm='const ADMIN='+json.dumps(json.loads(_a))+';'
r=lambda f:open('src/'+f).read()
open(os.environ.get('OUT','sribnyi-ostriv.html'),'w').write(f'''<!DOCTYPE html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Срібний острів, театр у Києві: афіша і квитки</title><meta name="description" content="Афіша і квитки театру «Срібний острів» у Києві. Комедії, трагікомедії, вистави для дітей. Журнал про театр."><meta name="theme-color" content="#050507"><style>{css}{r('style.css')}</style></head><body><a class="skip" href="#app">До змісту</a><main id="app" tabindex="-1"></main><dialog id="dlg" aria-label="Перегляд відео"></dialog><script>{adm}{ph}{r('data.js')}{r('articles.js')}{r('art.js')}{r('curtain.js')}{r('app.js')}{r('en.js')}{r('i18n.js')}{r('magazine.js')}{r('school.js')}{r('stagefilm.js')}{r('cinema.js')}{r('house.js')}{r('edit.js')}{r('stage.js')}{r('enadmin.js')}{r('cabinet.js')}{r('fx.js')}</script></body></html>''')
