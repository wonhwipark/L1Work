// The reader's place during refresh, one failed read, another tab, long and cut texts, a newer version. argv: html, detail.json, soft (print, do not stop)
const fs=require('fs'),{chromium}=require('playwright');const[,,H,D,SOFT]=process.argv;
const html=fs.readFileSync(H,'utf8'),real=JSON.parse(fs.readFileSync(D)),copy=x=>JSON.parse(JSON.stringify(x));let n=0,bad=0;
const ok=(c,m)=>{n++;if(!c){bad++;if(!SOFT)throw Error(m);console.log('  no:',m)}};
(async()=>{const b=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{});
const mk=async(w,h)=>{const c=await b.newContext({viewport:{width:w,height:h}}),p=await c.newPage(),S={delay:0,mode:'ok',rev:1,viewer:(/data-viewer="([\d.]+)"/.exec(html)||[])[1],edit:x=>x},errs=[];p.setDefaultTimeout(5000);p.on('pageerror',e=>errs.push(String(e)));
 await p.addInitScript(()=>{window.__h=false;Object.defineProperty(document,'hidden',{get:()=>window.__h});const s=window.setInterval;window.setInterval=(f,t)=>t===60000?(window.__tick=f,0):s(f,t)});
 await p.route('http://viewer.test/**',async r=>{const u=new URL(r.request().url()),J=(o,s=200)=>r.fulfill({status:s,contentType:'application/json',body:JSON.stringify(o)}).catch(()=>{});
  if(u.pathname==='/work/')return r.fulfill({status:200,contentType:'text/html; charset=utf-8',body:html});
  if(u.pathname==='/login')return r.fulfill({status:200,contentType:'text/html',body:'login'});
  const mode=S.mode,rev=S.rev;if(S.delay)await new Promise(x=>setTimeout(x,S.delay));
  if(mode==='down')return r.abort().catch(()=>{});if(mode==='503')return J({status:'unavailable'},503);if(mode==='403')return J({status:'denied'},403);if(mode==='html')return r.fulfill({status:200,contentType:'text/html',body:'<h1>login</h1>'});if(mode==='502')return r.fulfill({status:502,contentType:'text/html',body:'bad gateway'});
  if(mode==='unsupported')return J({status:'unsupported'},503);
  if(u.pathname.endsWith('/works')){const o=+u.searchParams.get('offset'),q=u.searchParams.get('q');let rows=Array.from({length:120},(_,i)=>({id:'T-'+(i+1),title:'SOC-'+(i+1)+' · 업무 '+(i+1),updated_at:'2026-12-30T00:00:0'+rev+'Z'})).filter(x=>x.title.includes(q));
   if(rev===2)rows.unshift(...rows.splice(60,1));
   return J({status:'ok',scope:'S',viewer:S.viewer,revision:String(rev).repeat(64),offset:o,total:rows.length,next_offset:o+50<rows.length?o+50:null,items:rows.slice(o,o+50)})}
  const d=S.edit(copy(real));d.work_id=u.searchParams.get('work_id');if(d.receipt)delete d.receipt;return J({status:'ok',scope:'S',identity:{work_id:d.work_id,revision:d.revision,run_id:d.run_id},detail:d})});
 await p.goto('http://viewer.test/work/');await p.locator('.row').first().waitFor();
 const at=s=>p.evaluate(s=>s==='page'?scrollY:document.querySelector(s).scrollTop,s),put=(s,y)=>p.evaluate(([s,y])=>{s==='page'?scrollTo(0,y):document.querySelector(s).scrollTop=y},[s,y]),tick=(ms=500)=>p.evaluate(()=>{window.__tick()}).then(()=>p.waitForTimeout(ms)),text=()=>p.innerText('body');
 return {c,p,S,errs,at,put,tick,text,hide:async v=>{await p.evaluate(v=>{window.__h=v;document.dispatchEvent(new Event('visibilitychange'))},v)}}};
await Promise.all([(async()=>{ // PC: 1 and 2
 const {c,p,S,errs,at,put,tick}=await mk(1366,650);await p.locator('.glance').waitFor();await p.waitForTimeout(400);
 await put('.side',2500);await tick();ok(Math.abs(await at('.side')-2500)<5,'1 list stays on refresh: '+await at('.side'));
 S.rev=2;await tick();ok(Math.abs(await at('.side')-2500)<5,'1 list stays when its content changed: '+await at('.side'));
 S.delay=600;await put('.pane',0);await p.evaluate(()=>window.__tick());await p.waitForTimeout(200);await put('.pane',700);await p.waitForTimeout(1500);ok(await at('.pane')===700,'2 detail stays while waiting: '+await at('.pane'));
 S.edit=d=>{d.overview.impact='새로 적힌 영향 '.repeat(30);return d};await p.evaluate(()=>window.__tick());await p.waitForTimeout(200);await put('.pane',500);
 const seen=()=>p.evaluate(()=>{const t=document.querySelector('.pane').getBoundingClientRect().top+60;const e=[...document.querySelectorAll('.pane .try')].find(e=>e.getBoundingClientRect().top>=t);return e?[e.dataset.try,Math.round(e.getBoundingClientRect().top)].join():''});
 const was=await seen();await p.waitForTimeout(1600);const now=await seen();ok((await p.innerText('.pane')).includes('새로 적힌 영향'),'2 new content shown');ok(was===now||Math.abs(was.split(',')[1]-now.split(',')[1])<400,'2 place kept after a redraw '+was+' '+now);
 S.delay=0;S.rev=1;await p.getByRole('button',{name:'다음 →'}).click();await p.locator('[data-work="T-51"]').waitFor();S.rev=2;await tick();ok(await p.locator('[data-work="T-1"]').count()===0&&(await p.innerText('.pager')).includes('2 페이지'),'1 the list page stays');
 ok(!errs.length,errs.join());await c.close()})(),
(async()=>{ // PC: 3
 const {c,p,S,errs,at,put,tick,text}=await mk(1536,730);await p.fill('#search','업무 1');await p.waitForTimeout(700);await p.locator('[data-work="T-14"]').click();await p.locator('.glance').waitFor();await p.waitForTimeout(400);await put('.pane',300);
 for(const mode of ['503','down','502']){S.mode=mode;await tick();ok(await p.locator('.glance').count()===1&&await p.inputValue('#search').catch(()=>'')==='업무 1'&&await p.locator('.row.selected').getAttribute('data-work',{timeout:500}).catch(()=>'')==='T-14','3 '+mode+' keeps the work and the search');ok(/받지 못했습니다/.test(await text()),'3 '+mode+' tells');ok(await at('.pane').catch(()=>-1)===300,'3 '+mode+' keeps the place');
  S.mode='ok';await p.getByRole('button',{name:'다시 확인'}).click();await p.waitForTimeout(500);ok(!/받지 못했습니다/.test(await text())&&await p.inputValue('#search').catch(()=>'')==='업무 1','3 '+mode+' recovers')}
 if(SOFT){await p.reload();await p.locator('.glance').waitFor()}
 S.mode='503';await p.locator('.row').nth(4).click();await p.waitForTimeout(500);ok(await p.locator('.row').count()>5&&await p.locator('.pane .stop').count()===1,'3 a work that cannot be opened keeps the list');S.mode='ok';await p.locator('.pane .stop button').click({timeout:800}).catch(()=>{});await p.waitForTimeout(500);ok(await p.locator('.pane .glance').count()===1&&await p.locator('.strip').count()===0,'3 and opens on retry');
 for(const mode of ['403','html','unsupported']){S.mode=mode;await tick();ok(await p.locator('.row,.glance,.strip').count()===0,'3 '+mode+' clears');S.mode='ok';await p.getByRole('button',{name:'다시 확인'}).click();await p.locator('.row').first().click();await p.locator('.glance').waitFor()}
 S.mode='503';await p.reload();await p.locator('.stop').waitFor();S.mode='ok';await p.getByRole('button',{name:'다시 확인'}).click();await p.locator('.glance').waitFor();ok(true,'3 first load recovers');
 ok(!errs.length,errs.join());await c.close()})(),
(async()=>{ // long and cut texts: 4 and 5
 const {c,p,S,errs}=await mk(1366,650);const todo='남은 확인 항목을 차례로 적는다. '.repeat(16).slice(0,286)+' 끝표시',cut='긴 현상 기록 '.repeat(40).slice(0,220)+'…';
 S.edit=d=>{d.overview.todo={items:[todo],more:0,at:'',due:''};d.overview.symptom=cut;d.overview.documents=[{group:'요약',label:'README',path:'/w/README.md'}];return d};
 for(const w of [1366,390]){await p.setViewportSize({width:w,height:740});await p.goto('about:blank');await p.goto('http://viewer.test/work/');await p.locator('.row').first().click();if(w<960)await p.getByRole('button',{name:'자세히 보기'}).click();await p.locator('.brief').waitFor();
 ok(await p.evaluate(t=>[...document.querySelectorAll('.brief .main')].some(e=>e.textContent===t&&e.scrollHeight<=e.clientHeight+1),todo),'4 whole remaining work at '+w);
 const t=await p.innerText('.brief');ok(!t.includes('문제 전체')&&t.includes('앞부분'),'5 cut text is named as cut at '+w);ok(await p.locator('.cut a[href="/w/README.md"]').count()>0,'5 link to README at '+w)}
 S.edit=d=>{d.overview.todo={items:['짧은 일'],more:0,at:'',due:''};return d};await p.setViewportSize({width:1366,height:650});await p.goto('about:blank');await p.goto('http://viewer.test/work/');await p.locator('.brief').waitFor();ok(!(await p.innerText('.brief')).includes('남은 일 전체'),'4 short one is not repeated');
 ok(!errs.length,errs.join());await c.close()})(),
(async()=>{ // another tab: 6
 for(const w of [1366,390]){const {c,p,S,errs,at,put,hide}=await mk(w,650);const box=w<960?'page':'.pane';if(w<960){await p.locator('.row').first().click();await p.getByRole('button',{name:'자세히 보기'}).click()}await p.locator('.pane .glance').waitFor();await p.waitForTimeout(400);
 const fold=p.locator('.pane details',{hasText:'기록 상태'}).last();await fold.locator('summary').click();const max=await p.evaluate(s=>s==='page'?document.documentElement.scrollHeight-innerHeight:document.querySelector(s).scrollHeight-document.querySelector(s).clientHeight,box),y=Math.min(2000,max);await put(box,y);
 await hide(true);await p.waitForTimeout(100);await hide(false);await p.waitForTimeout(700);ok(Math.abs(await at(box)-y)<2,'6 place after another tab at '+w+': '+y+' '+await at(box));ok(await p.evaluate(()=>[...document.querySelectorAll('.pane details')].some(e=>e.open&&e.textContent.startsWith('기록 상태'))),'6 opened item at '+w);
 S.mode='403';await hide(true);await hide(false);await p.waitForTimeout(500);ok(await p.locator('.row,.glance').count()===0,'6 permission is checked on return at '+w);ok(!errs.length,errs.join());await c.close()}})(),
(async()=>{ // a newer version: 7
 const {c,p,S,errs,at,put,tick,text}=await mk(1366,650);await p.locator('.glance').waitFor();await p.waitForTimeout(300);ok(await p.locator('.strip').count()===0,'7 nothing while equal');await put('.pane',400);S.viewer='0.8.3';await tick();const t=await text();ok(/0\.8\.3 버전으로 바뀌었습니다/.test(t)&&await p.locator('.glance').count()===1&&await at('.pane')===400,'7 notice, page unchanged');
 S.viewer=undefined;await tick();ok(/다른 버전/.test(await text()),'7 older server');await p.waitForTimeout(300);let loads=0;p.on('load',()=>loads++);const go=p.locator('.strip.newer button');if(await go.count()){await Promise.all([p.waitForEvent('load'),go.click()]);await p.locator('.row').first().waitFor()}ok(loads===1,'7 reload only when pressed');ok(!errs.length,errs.join());await c.close()})(),
(async()=>{ // phone: 1 and 2
 const {c,p,S,errs,at,put,tick}=await mk(390,740);await put('page',2000);S.delay=400;await p.evaluate(()=>window.__tick());await p.waitForTimeout(100);await put('page',2400);S.rev=2;await p.waitForTimeout(900);ok(await at('page')===2400,'1 phone list stays: '+await at('page'));await tick(1300);ok(Math.abs(await at('page')-2400)<2,'1 phone list stays on change: '+await at('page'));
 S.delay=0;await put('page',0);await p.locator('.row').first().click();await p.getByRole('button',{name:'자세히 보기'}).click();await p.locator('.pane .glance').waitFor();await p.waitForTimeout(400);S.delay=500;await p.evaluate(()=>window.__tick());await p.waitForTimeout(100);await put('page',800);await p.waitForTimeout(1500);ok(await at('page')===800,'2 phone detail stays: '+await at('page'));ok(!errs.length,errs.join());await c.close()})()]);
console.log(bad?'FAIL':'PASS','steady',n-bad,'of',n,'checks');await b.close();process.exit(bad?1:0)})().catch(e=>{console.error('FAIL',e.stack);process.exit(1)});
