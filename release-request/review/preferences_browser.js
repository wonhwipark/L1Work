// The published Viewer 0.5.8 (its real menu and preferences code) together with the new Work screen. argv: viewer-wiki-ui folder, html, menu script
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const W=process.argv[2],html=fs.readFileSync(process.argv[3],'utf8'),shots='',menu=fs.readFileSync(process.argv[4],'utf8');
let n=0;const ok=(c,m)=>{n++;if(!c)throw Error(m)};
const T={'.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.html':'text/html; charset=utf-8'};
let home=fs.readFileSync(W+'/index.html','utf8').replace('<button data-view="work">','<button data-view="work" data-open-new-work>').replace('<button data-view="files">','<button id="reference-open" type="button">Reference<span class="nav-note">자료</span></button>\n<button data-view="files">').replace('</head>','<script defer src="/new-work-menu.js"></script></head>').replace("connect-src 'none'","connect-src 'self'");
(async()=>{const b=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{}),c=await b.newContext({viewport:{width:1280,height:900}}),errs=[];
c.on('page',p=>{p.setDefaultTimeout(6000);p.on('pageerror',e=>errs.push(String(e)));p.on('console',m=>/Content Security/.test(m.text())&&errs.push(m.text()))});
await c.route('**/*',r=>{const u=new URL(r.request().url()),f=path.join(W,u.pathname);
 if(u.pathname==='/')return r.fulfill({contentType:T['.html'],body:home});
 if(u.pathname==='/new-work-menu.js')return r.fulfill({contentType:T['.js'],body:menu});
 if(u.pathname==='/work-new/')return r.fulfill({contentType:T['.html'],body:html});
 if(u.pathname.endsWith('/works'))return r.fulfill({contentType:'application/json',body:JSON.stringify({scope:'A',status:'ok',offset:0,revision:'1'.repeat(64),total:3,next_offset:null,items:[1,2,3].map(i=>({id:'TEST-'+i,title:'Work '+i}))})});
 if(u.pathname.endsWith('/detail')){const id={work_id:u.searchParams.get('work_id'),run_id:'r',revision:'v'};return r.fulfill({contentType:'application/json',body:JSON.stringify({scope:'A',status:'ok',identity:id,detail:{...id,status:'ok',title:'Selection '+id.work_id,events:[],evidence:[],workflow_refs:[]}})})}
 return fs.existsSync(f)&&fs.statSync(f).isFile()?r.fulfill({contentType:T[path.extname(f)]||'text/plain',body:fs.readFileSync(f)}):r.fulfill({status:404,body:''})});
const p=await c.newPage(),until=async(q,e)=>{for(let i=0;i<120;i++){if(await q.evaluate(e).catch(()=>false))return;await q.waitForTimeout(50)}throw Error('until '+e)};
const old=()=>p.evaluate("[...document.querySelectorAll('.view-nav button')].filter(b=>getComputedStyle(b).display!=='none').map(b=>[...b.childNodes].find(x=>x.nodeType===3).data.trim()).join()"),now=(q=p)=>q.evaluate("[...document.querySelectorAll('#menu a')].map(a=>a.textContent).join()");
const same=async(w,m)=>{const a=await old();ok(a===w,m+' old: '+a);await p.click('[data-open-new-work]');await until(p,"location.pathname==='/work-new/'&&document.querySelector('h1')");const z=await now();ok(z===w,m+' new: '+z)};
const goto=async()=>{await p.goto('http://viewer.test/');await until(p,"document.querySelector('#l1pref-open')&&localStorage.getItem('l1-menu')");await p.waitForTimeout(250)};
await goto();const before=await p.evaluate("document.querySelector('.view-nav').innerHTML");
await same('오늘의 업무,Work,Knowledge,Recovery,Source Map,Reference','default');
// open preferences from Work and come back to the same item
await p.locator('[data-work="TEST-3"]').click();await until(p,"document.querySelector('h1').textContent==='Selection TEST-3'");
await p.click('#prefs');await until(p,"location.pathname==='/'&&document.querySelector('#l1pref-dialog')&&!document.querySelector('#l1pref-dialog').hidden");await p.locator('[data-l1-menu-set]').waitFor();
if(shots)await p.screenshot({path:shots+'/pref-dialog.png'});
const mine=p.locator('[data-l1-menu-set]');ok(await mine.locator('input').count()===4,'only uncovered menus get a box '+await mine.locator('input').count());
await mine.getByLabel('Recovery',{exact:true}).uncheck();for(let i=0;i<3;i++)await p.getByRole('button',{name:'Reference 위로',exact:true}).click();
await p.locator('[data-group=nav][data-key=knowledge]').uncheck();await p.getByRole('button',{name:'저장',exact:true}).click();
await until(p,"location.pathname==='/work-new/'&&document.querySelector('h1')?.textContent==='Selection TEST-3'");await p.waitForTimeout(300);
ok(await now()==='오늘의 업무,Work,Reference,Source Map','saved, back on the same work: '+await now());
await goto();ok(await old()==='오늘의 업무,Work,Reference,Source Map','old menu follows: '+await old());
await p.locator('#source-map-open').click();await until(p,"location.hash==='#/source-map'");await goto();
// another tab changes the preference: the open Work page follows
const q=await c.newPage();await q.goto('http://viewer.test/work-new/');await q.locator('#menu a').first().waitFor();
await p.click('#l1pref-open');await p.locator('[data-group=nav][data-key=knowledge]').check();await p.locator('[data-group=nav][data-key=files]').check();await p.locator('[data-select=theme]').selectOption('dark');await p.getByRole('button',{name:'저장',exact:true}).click();
await until(q,"document.querySelectorAll('#menu a').length===6&&document.documentElement.dataset.theme==='dark'");ok(await now(q)==='오늘의 업무,Work,Reference,Knowledge,Source Map,전체 파일','live '+await now(q));
await q.click('#theme');ok(await q.evaluate("document.documentElement.dataset.theme")==='light','own look wins');
await p.goto('http://viewer.test/work-new/');await p.locator('[data-work="TEST-2"]').click();await until(p,"document.querySelector('h1').textContent==='Selection TEST-2'");await p.reload();await until(p,"document.querySelector('h1')?.textContent==='Selection TEST-2'");await goto();
// each menu opens its own page
for(const [t,h] of [['Source Map','#/source-map'],['오늘의 업무','#/today']]){await q.goto('http://viewer.test/work-new/');await q.locator('#menu a',{hasText:t}).click();await until(q,`location.pathname==='/'&&location.hash==='${h}'`)}
// cancel keeps, reset returns to the first order
await p.click('#l1pref-open');await p.getByRole('button',{name:'Knowledge 위로',exact:true}).click();await p.getByRole('button',{name:'취소',exact:true}).click();await p.waitForTimeout(250);ok((await old()).startsWith('오늘의 업무,Work,Reference'),'cancel');
await p.click('#l1pref-open');await p.getByRole('button',{name:'기본값 초기화',exact:true}).click();await p.getByRole('button',{name:'저장',exact:true}).click();await p.waitForTimeout(250);
ok(await old()==='오늘의 업무,Work,Knowledge,Recovery,Source Map,Reference','reset '+await old());ok(await p.evaluate("localStorage.getItem('l1workspace:viewer:menu:v1:anonymous')")===null,'nothing left');
await goto();ok(await p.evaluate("document.querySelector('.view-nav').innerHTML")===before,'untouched when never set');
// a broken value is ignored
await p.evaluate("localStorage.setItem('l1workspace:viewer:menu:v1:anonymous','{\"order\":5,\"hide\":[\"Work\",7]}')");await goto();ok((await old()).startsWith('오늘의 업무,Work,'),'broken value');
await p.setViewportSize({width:390,height:800});await p.goto('http://viewer.test/work-new/');await p.locator('.row').first().waitFor();ok(await p.evaluate('document.documentElement.scrollWidth<=390'),'phone width');if(shots)await p.screenshot({path:shots+'/pref-phone.png'});
ok(!errs.length,errs.join('\n'));console.log('PASS preferences',n,'checks');await b.close()})().catch(e=>{console.error('FAIL',e.stack);process.exit(1)});
