// History, keys, search, menu, permissions. Narrow and wide. argv: html, menu script, li (optional)
const fs=require('fs'),{chromium}=require('playwright');const html=fs.readFileSync(process.argv[2],'utf8'),menu=fs.readFileSync(process.argv[3],'utf8');
let n=0;const ok=(c,m)=>{n++;if(!c)throw Error(m)};
const HOME='<!doctype html><script src="/m.js" defer></script><nav>'+(process.argv[4]?'<ul><li><button>Today</button><li><button id=w data-open-new-work><b>W</b></button><li><button>Knowledge</button></ul>':'<button>Today</button><button id=w data-open-new-work>W</button><button>Knowledge</button><button>Reference</button><button>Recovery</button><button>Source Map</button>')+'</nav><p id=o></p><script src="/a.js"></script>';
const APP='for(const b of document.querySelectorAll("button"))b.addEventListener("click",()=>{o.textContent="old "+b.textContent})';
(async()=>{const b=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{});
const mk=async(w,h)=>{const c=await b.newContext({viewport:{width:w,height:h}}),p=await c.newPage(),errs=[],S={mode:'ok',scope:'A',rev:1,off:false,peeks:0,worksQ:[]};p.setDefaultTimeout(6000);p.on('pageerror',e=>errs.push(String(e)));
const data=Array.from({length:164},(_,i)=>({id:'TEST-'+(i+1),title:'SOC-'+(i+1)+' · Work '+(i+1)}));
await p.route('**/*',async r=>{const u=new URL(r.request().url()),J=(o,s=200)=>r.fulfill({status:s,contentType:'application/json',body:JSON.stringify(o)});
if(u.pathname==='/')return r.fulfill({status:200,contentType:'text/html',headers:{'content-security-policy':"default-src 'none'; script-src 'self'; connect-src 'self'"},body:HOME});
if(u.pathname==='/m.js'||u.pathname==='/a.js')return r.fulfill({status:200,contentType:'text/javascript',body:u.pathname==='/m.js'?menu:APP});
if(u.pathname==='/work-new/')return r.fulfill({status:S.off?503:200,contentType:'text/html; charset=utf-8',body:html});
const mode=S.mode,scope=S.scope,rev=S.rev;
if(mode==='denied')return J({status:'denied'},403);if(mode==='slow')await new Promise(x=>setTimeout(x,500));
if(u.pathname.endsWith('/works')){const o=+u.searchParams.get('offset'),q=u.searchParams.get('q');S.worksQ.push(q);let rows=data.filter(x=>x.title.includes(q));if(rev===2)rows=[...rows].reverse();
return J({scope,status:'ok',offset:o,revision:String(rev).repeat(64),total:rows.length,next_offset:o+50<rows.length?o+50:null,items:rows.slice(o,o+50)})}
if(u.pathname.endsWith('/detail')){S.peeks++;const id=u.searchParams.get('work_id');if(mode==='unbound')return J({status:'unbound'});const identity={work_id:id,run_id:'r',revision:'v'};return J({scope,status:'ok',identity,detail:{...identity,status:'ok',title:'Selection '+id,events:[],evidence:[],workflow_refs:[]}})}
return r.fulfill({status:404,body:''})});
return {c,p,S,errs,until:e=>p.waitForFunction(e).catch(()=>{throw Error('until '+e)}),click:t=>p.getByRole('button',{name:t,exact:true}).click()}};
await Promise.all([(async()=>{ // phone
 const {c,p,S,errs,until,click}=await mk(360,740);await p.goto('http://viewer.test/work-new/');await until("document.querySelectorAll('.row').length===50&&!isSecureContext");
 ok(await p.locator('.pane').isHidden(),'list first');await click('다음 →');await p.locator('[data-work="TEST-51"]').waitFor();await p.evaluate("scrollTo(0,2000)");await p.waitForTimeout(100);
 await p.locator('[data-work="TEST-75"]').click();await until("document.querySelector('h1')?.textContent==='Selection TEST-75'&&document.querySelector('details')");ok(await p.evaluate('scrollY')===0,'detail starts at top');
 await p.goBack();await until("document.querySelector('.selected')?.dataset.work==='TEST-75'&&scrollY>1000");
 await p.waitForTimeout(400);S.rev=2;await click('새로고침');await until("document.querySelector('.selected')?.dataset.work==='TEST-75'&&document.querySelector('.pager').textContent.includes('2 페이지')");
 await p.fill('#search','Work 164');await until("document.querySelectorAll('.row').length===1");ok(!S.worksQ.includes('W'),'debounced');
 S.mode='unbound';await p.locator('.row').click();await until("document.querySelector('.warn')?.textContent.includes('실행 ID')");S.mode='ok';await click('목록으로 돌아가기');await until("document.querySelector('#search')?.value==='Work 164'&&document.querySelector('.row')");
 await p.locator('.row').click();await until("document.querySelector('h1')");await click('업무 목록');await until("document.querySelector('#app').dataset.view==='list'");
 await p.locator('.row').first().click();await until("document.querySelector('h1')?.textContent.startsWith('Selection')");const kept=await p.innerText('h1');await p.reload();await p.waitForFunction(k=>document.querySelector('h1')?.textContent===k,kept);await click('업무 목록');await until("document.querySelector('#app').dataset.view==='list'&&document.querySelector('.row')");ok(true,'reload keeps the work, back opens the list');await p.fill('#search','');await until("document.querySelectorAll('.row').length===50");
 S.mode='slow';p.evaluate('refreshWork()');await p.waitForTimeout(50);S.mode='denied';p.evaluate('refreshWork()');await p.waitForTimeout(800);ok(await p.locator('.row').count()===0&&(await p.innerText('body')).includes('접근 권한'),'denied clears');
 S.mode='ok';await click('다시 확인');await p.locator('.row').first().waitFor();S.scope='B';await p.evaluate("dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))");await until("!document.querySelector('.row')&&document.body.innerText.includes('접근 권한')");
 await click('다시 확인');await p.locator('.row').first().waitFor();ok(await p.evaluate('document.documentElement.scrollWidth<=360'),'width');
 await p.evaluate('L1Workspace.clear()');ok(!(await p.innerText('#app')),'clear');ok(!errs.length,errs.join());await c.close()})(),
(async()=>{ // computer
 const {c,p,S,errs,until,click}=await mk(1280,800);await p.goto('http://viewer.test/');await p.waitForTimeout(300);await p.click('#w');
 await until("location.pathname==='/work-new/'&&document.querySelector('h1')?.textContent==='Selection TEST-1'");ok(c.pages().length===1,'same tab');
 ok((await p.locator('#menu').innerText()).replace(/\s+/g,' ').startsWith('Today Work Knowledge'),'menu names');
 await p.locator('[data-work="TEST-4"]').click();await until("document.querySelector('h1')?.textContent==='Selection TEST-4'");ok(await p.locator('.row').count()===50,'list stays');
 await p.keyboard.press('j');await until("document.querySelector('h1')?.textContent==='Selection TEST-5'&&document.querySelector('.selected').dataset.work==='TEST-5'");
 for(let i=0;i<15;i++)await p.keyboard.press('j');await until("document.querySelector('h1')?.textContent==='Selection TEST-20'");
 ok(await p.evaluate("(()=>{const r=document.querySelector('.selected').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+1})()"),'selection in sight');
 await click('이전 업무 (K)');await until("document.querySelector('h1')?.textContent==='Selection TEST-19'");
 await p.keyboard.press('/');await p.keyboard.type('Work 16');await until("document.querySelectorAll('.row').length===6");ok(await p.evaluate("document.activeElement.id==='search'&&document.activeElement.value==='Work 16'"),'typing kept');ok((await p.innerText('h1'))==='Selection TEST-19','detail stays while searching');
 await click('검색 지우기');await until("document.querySelectorAll('.row').length===50");
 await click('다음 →');await until("document.querySelector('.row').dataset.work==='TEST-51'");
 await p.click('#theme');ok(await p.evaluate("document.documentElement.dataset.theme")==='dark','theme');await p.reload();await p.locator('.row').first().waitFor();ok(await p.evaluate("document.documentElement.dataset.theme")==='dark','theme kept');
 S.mode='unbound';await p.locator('[data-work="TEST-3"]').click();await until("document.querySelector('.pane .warn')?.textContent.includes('실행 ID')");ok(await p.locator('.row').count()===50,'list stays on error');S.mode='ok';
 await p.locator('#menu a',{hasText:'Knowledge'}).click();await until("location.pathname==='/'&&o.textContent==='old Knowledge'");await p.reload();await p.waitForTimeout(400);ok(await p.innerText('#o')==='','asked once');
 await p.click('#w');await until("location.pathname==='/work-new/'");await p.locator('.row').first().waitFor();await p.locator('[data-work="TEST-2"]').click();await until("document.querySelector('h1')?.textContent==='Selection TEST-2'");await p.goBack();await until("location.pathname==='/'");
 S.off=true;await p.evaluate("dispatchEvent(new Event('focus'))");await p.waitForTimeout(300);await p.click('#w');await p.waitForTimeout(200);ok(await p.innerText('#o')==='old W','old Work when off');
 S.off=false;await p.evaluate("localStorage.setItem('l1-menu',JSON.stringify({home:'//evil/x',items:['A']}))");await p.goto('http://viewer.test/work-new/');await p.locator('.row').first().waitFor();ok(await p.locator('#menu').isHidden(),'bad home ignored');
 await until("document.querySelector('h1')&&document.querySelector('.pane details')");await p.waitForTimeout(200);S.mode='denied';await click('새로고침');await until("!document.querySelector('.row')&&document.body.innerText.includes('접근 권한')");ok(!errs.length,errs.join());await c.close()})()]);
console.log('PASS navigation',n,'checks');await b.close()})().catch(e=>{console.error('FAIL',e.stack);process.exit(1)});
