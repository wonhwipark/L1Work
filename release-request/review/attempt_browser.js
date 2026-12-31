// Attempt view of the packaged Work page. argv: html, attempts.json (from vtest.py), screenshot dir (optional)
const fs=require('fs'),{chromium}=require('playwright');const[,,H,A,S]=process.argv;
const html=fs.readFileSync(H,'utf8'),real=JSON.parse(fs.readFileSync(A)),ok=(c,m)=>{if(!c)throw Error(m)};
(async()=>{const b=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{});
const p=await b.newPage({viewport:{width:1000,height:900},deviceScaleFactor:2});const errs=[];p.on('pageerror',e=>errs.push(String(e)));
let attempts;await p.route('**/*',r=>{const u=new URL(r.request().url());const J=o=>r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(o)});
if(u.pathname==='/work/')return r.fulfill({status:200,contentType:'text/html; charset=utf-8',body:html});
if(u.pathname.endsWith('/works'))return J({status:'ok',scope:'S',revision:'a'.repeat(64),offset:0,total:1,next_offset:null,items:[{id:'DEMO-1',title:'가상 TX 오류'}]});
if(u.pathname.endsWith('/detail')){const id={work_id:'DEMO-1',revision:'r1',run_id:'RUN-1'};const d={...id,status:'ok',title:'가상 TX 오류',analysis:'갱신 순서 확인',events:[],workflow_refs:[],evidence:[{id:'E1',at:'2026-12-29T00:00:00+00:00',result:'PASS',text:'T1 통과'}]};if(attempts!==undefined)d.attempts=attempts;return J({status:'ok',scope:'S',identity:id,detail:d})}
return r.fulfill({status:404,body:''})});
const open=async a=>{attempts=a;await p.goto('http://viewer.test/work/');await p.locator('.row').click();await p.locator('h1',{hasText:'가상 TX 오류'}).waitFor();await p.locator('details').first().waitFor();return p.locator('.pane').innerText()};
real.adopted.items[0].at='2026-12-28T22:59:00+00:00';let t=await open(undefined);ok(!t.includes('시도')&&await p.locator('table').count()===0,'old pair must keep the old view');
t=await open(real.adopted);if(S)await p.screenshot({path:S+'/adopted.png',fullPage:true});
ok(t.includes('최종 내용 (3차 채택)')&&t.includes('장비 재시험')&&t.includes('시도 비교 (전체 3회)')&&t.includes('경계 조건 빠짐 / 방향은 맞음'),t);
ok(await p.locator('tbody tr').count()===3&&(await p.locator('tr.adopted').innerText()).includes('3차 (채택)'),'rows');ok(t.includes('2026-12-29'),'KST date');
ok(t.includes('초기화만으로는 재발 <b>x</b>')&&await p.locator('.pane b').count()===0,'text must not become HTML');
ok(await p.locator('header').innerText().then(x=>x.includes('Viewer 0.8.3')),'version');
await p.setViewportSize({width:360,height:740});ok(await p.evaluate(()=>document.body.scrollWidth<=360),'mobile width');if(S)await p.screenshot({path:S+'/mobile.png',fullPage:true});await p.setViewportSize({width:1000,height:900});
t=await open(real.candidate);ok(t.includes('현재 유력안 (3차, 채택 전)')&&t.includes('최종안으로 채택할지 결정')&&!t.includes('(채택)'),t);
const many=[1,2,3,4,5,6].map(n=>({...real.adopted.items[0],number:n,result:n===1?'PASS':'FAIL'}));
t=await open({status:'ok',items:many,final:{...real.adopted.final,number:1}});ok(t.includes('전체 6회 중 4회 표시')&&t.includes('이전 시도 2회')&&t.includes('1차 (채택)'),t);
await p.locator('summary',{hasText:'이전 시도'}).click();await p.evaluate(()=>{window.dispatchEvent(new Event('x'))});
t=await open({status:'partial',items:real.adopted.items.slice(1),final:{state:'UNKNOWN'}});ok(t.includes('최종안을 확인할 수 없습니다')&&t.includes('확인된 2회')&&t.includes('표시하지 않았습니다'),t);
for(const bad of ['x',{status:'ok',items:'x'},{status:'ok',items:[{number:1},{number:1}]},{private:true,status:'ok',items:real.adopted.items}]){t=await open(bad);ok(!t.includes('시도 비교')&&t.includes('현재 판단'),'bad data must be ignored')}
t=await open({status:'ok',items:[],final:null});ok(!t.includes('시도'),'no attempts');
await p.evaluate(()=>L1Workspace.clear());ok(await p.locator('#app').innerText()==='','logout');ok(!errs.length,errs.join());
console.log('PASS attempt view in browser');await b.close()})().catch(e=>{console.error('FAIL',e.message);process.exit(1)});
