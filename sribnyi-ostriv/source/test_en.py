import json,os,mkt,re
from playwright.sync_api import sync_playwright as P
PW=mkt.build();U='file:///home/claude/site/t-ostriv.html';R=[]
def ok(n,c,x=''):R.append(bool(c));print('OK ' if c else 'FAIL',n,'' if c else x)
VIS="""()=>{const w=document.createTreeWalker($('#app'),4),o=[];while(w.nextNode()){const e=w.currentNode;if(/[а-яіїєґ]/i.test(e.data)&&!e.parentElement.closest('.cab,.lg,.lng,script'))o.push(e.data.trim().slice(0,60))}for(const e of $$('#app *'))for(const a of ['alt','title','aria-label','placeholder']){const v=e.getAttribute(a);if(v&&/[а-яіїєґ]/i.test(v)&&!e.closest('.cab,.lg,.lng'))o.push(a+':'+v.slice(0,50))}return o}"""
with P() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);E=[]
    c=b.new_context(viewport={'width':1366,'height':820},timezone_id='Europe/Kyiv',reduced_motion='reduce');c.route('http*://**',lambda r:r.fulfill(status=200,body='x'));g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.goto(U);g.wait_for_timeout(300);ok('типово українська',g.inner_text('.nav >> nth=0').startswith('Афіша') and g.evaluate("document.documentElement.lang")=='uk')
    g.click('.lng >> text=ENG');g.wait_for_timeout(200);ok('ENG вмикає англійську',"What’s on" in g.inner_text('.nav') and g.evaluate("document.documentElement.lang")=='en' and 'lang=en' in g.url)
    ok('коротка дата',g.locator('.conc [name=s] option').first.inner_text()=='Sat, 26 Dec, 12:00',g.locator('.conc [name=s] option').first.inner_text());ok('перехід до змісту',g.locator('.skip').text_content()=='Skip to content');ok('заголовок вкладки',g.title().startswith('Sribnyi Ostriv, a theatre'),g.title())
    for t,h in (("What’s on",'afisha'),('Plays','plays'),('Actors','people'),('News','board'),('Journal','journal'),('Workshop','craft'),('Cinema','cinema'),('Theatre','theatre')):
        g.click(f'.nav >> text="{t}"');g.wait_for_timeout(120);ok('меню '+t,g.url.endswith(h));ok('без української: '+h,not g.evaluate(VIS),g.evaluate(VIS)[:4])
    g.click('.nav >> text="Journal"');g.wait_for_timeout(100)
    for i in range(g.locator('.chip').count()):
        g.locator('.chip').nth(i).click();n=g.locator('[data-cat]:visible').count();ok(f'рубрика {i} {g.locator(".chip").nth(i).inner_text()}',n>0 and (i==0 or n<g.locator('[data-cat]').count()))
    for i in range(3):g.click('[data-a=mnext]')
    ok('журнал гортається','Spread 3 of' in g.inner_text('.mpos'),g.inner_text('.mpos'))
    g.click('.nav >> text="Workshop"');g.wait_for_timeout(100)
    for q in('voice','camera','light','mask'):g.fill('#sq',q);ok('пошук '+q,0<g.locator('#sl li:visible').count()<31,g.locator('#sl li:visible').count())
    g.fill('#sq','голос');ok('пошук українською теж діє',g.locator('#sl li:visible').count()>0);g.fill('#sq','')
    g.evaluate("location.hash='#/craft/hagen'");g.wait_for_timeout(150);g.click('.qo .btn >> nth=0');ok('відповідь англійською',g.inner_text('.qr') in('Yes, exactly.','Not quite. The correct answer is highlighted.'))
    g.evaluate("location.hash='#/music'");g.wait_for_timeout(150);g.click('[data-a=tmood] >> text="Sorrow"');ok('настрій',0<g.locator('.tr:visible').count()<19)
    ok('підпис англійською',not re.search('[а-яіїє]',g.evaluate("tcredit(db.tracks[0])+tcredit(db.tracks.find(t=>/Шоу/.test(t.by)))")),g.evaluate("tcredit(db.tracks[0])+tcredit(db.tracks.find(t=>/Шоу/.test(t.by)))"))
    g.evaluate("location.hash='#/play/kaidash'");g.wait_for_timeout(150);g.click('.cast >> text=Valeriia Dukhota');g.wait_for_timeout(120);ok('ім’я веде на сторінку',g.url.endswith('dukhota') and g.locator('h1').inner_text()=='Valeriia Dukhota')
    g.reload();g.wait_for_timeout(300);ok('мова лишилася після оновлення',g.evaluate('LANG')=='en');g.goto('about:blank');g.goto(U+'#/afisha');g.wait_for_timeout(300);ok('мова запам’яталася',g.evaluate('LANG')=='en')
    ok('дата',re.search(r'December',g.inner_text('.rows')) and 'Saturday' in g.inner_text('.rows'))
    g.evaluate("window.scrollTo(0,300)");g.evaluate("setLang('uk')");g.wait_for_timeout(200);ok('УКР повертає',g.inner_text('h1')=='Афіша' and 'lang' not in g.url)
    ok('українською нічого англійського',not g.evaluate("[...document.querySelectorAll('.nav a,.btn')].some(x=>/^(Buy|Plays|Journal)/.test(x.textContent))"))
    # адміністратор
    g.evaluate("location.hash='#/cabinet'");g.wait_for_timeout(150);g.fill('[name=p1]',PW);g.click('.lg .btn.sil');g.wait_for_selector('.cab',timeout=9000)
    g.click('.tabs >> text=Англійська');g.wait_for_timeout(200);ok('усе перекладено','Усе перекладено' in g.inner_text('.pane'),g.evaluate("enNeed()").__str__()[:400])
    g.evaluate("change(()=>db.shows[0].note='Початок о 13:00');route()");g.wait_for_timeout(150);ok('нова фраза в списку',g.locator('.enr textarea').count()==1)
    g.fill('.enr textarea','Привіт');g.press('.enr textarea','Tab');ok('українське не приймає','англійський' in g.inner_text('.toast'))
    g.fill('.enr textarea','Starts at 13:00');g.press('.enr textarea','Tab');g.wait_for_timeout(100);ok('збережено',g.evaluate("db.en['Початок о 13:00']")=='Starts at 13:00')
    g.fill('#enq','груш');g.wait_for_timeout(100);ok('пошук перекладу',g.locator('#enr .enr').count()>0)
    g.screenshot(path='/tmp/en_admin.png')
    g.click('[data-a=enview]');g.wait_for_timeout(300);ok('перегляд англійською',g.evaluate('LANG')=='en' and 'Starts at 13:00' in g.inner_text('#afisha'));ok('кнопка змін лишилася',g.locator('.ebar').count()==1)
    g.evaluate("location.hash='#/cabinet/help'");g.wait_for_timeout(200);ok('кабінет українською','Помічник' in g.inner_text('.cab h1'))
    g.fill('.ask input[type=text]','як додати англійський переклад?')
    g.keyboard.press('Enter');g.wait_for_timeout(500);ok('помічник знає про англійську','«Англійська»' in g.inner_text('.cab'))
    ok('помилок немає',not E,E[:3])
    for w in(320,360,390,430,768,1000,1024,1180,1280,1366,1920):
        m=b.new_context(viewport={'width':w,'height':820},reduced_motion='reduce').new_page();m.goto(U+'?lang=en#/');m.wait_for_timeout(400)
        for h in('','afisha','people','journal','craft','cinema','tech','music','theatre','play/krykhitko'):
            m.evaluate("h=>location.hash='#/'+h",h);m.wait_for_timeout(120);o=m.evaluate("document.documentElement.scrollWidth-innerWidth");ok(f'{w} {h or "home"} без зсуву',o<=0,o)
        
        for l in('en','uk'):
            m.evaluate("l=>setLang(l)",l);m.wait_for_timeout(100)
            x=m.evaluate("()=>{const v=[...document.querySelectorAll('.top .brand,.top .lng,.top .burger,.top .nav>a,.top .nv>a')].filter(e=>e.offsetWidth).map(e=>[e.textContent.trim().slice(0,14),e.getBoundingClientRect()]);const bad=[];for(const [t,r] of v){if(r.right>innerWidth+.5||r.left<0)bad.push('край '+t);if(r.height>70)bad.push('рядки '+t)}for(let i=0;i<v.length;i++)for(let j=i+1;j<v.length;j++){const a=v[i][1],b=v[j][1];if(a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1)bad.push(v[i][0]+'×'+v[j][0])}return bad}")
            ok(f'{w} {l} шапка ціла',not x and m.locator('.lng').is_visible(),x)
            m.screenshot(path=f'/tmp/hd_{l}_{w}.png',clip={'x':0,'y':0,'width':w,'height':130})
        m.evaluate("setLang('en')")
        if w<981:
            m.evaluate("location.hash='#/afisha'");m.wait_for_timeout(100);m.click('.burger');ok(f'{w} меню відкрилось',m.locator('.nav >> text=Journal').is_visible());m.click('.nav >> text=Journal');m.wait_for_timeout(100);ok(f'{w} меню веде',m.url.endswith('journal'))
        m.evaluate("location.hash='#/'");m.wait_for_timeout(400);m.screenshot(path=f'/tmp/en_{w}.png')
        if w in(390,1366):
            for h in('craft','play/obman','people/raievskyi'):m.evaluate("h=>location.hash='#/'+h",h);m.wait_for_timeout(300);m.screenshot(path=f'/tmp/en_{w}_{h.split("/")[0]}.png')
print(sum(R),'з',len(R))
