// Work overview in a real browser. argv: html, detail.json (from overview_check.py), base url or -, screenshot dir
const fs=require('fs'),{chromium}=require('playwright');const[,,H,D,U,S]=process.argv;
const html=fs.readFileSync(H,'utf8'),real=JSON.parse(fs.readFileSync(D));let n=0;const ok=(c,m)=>{n++;if(!c)throw Error(m)},copy=x=>JSON.parse(JSON.stringify(x));
(async()=>{const b=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{});const p=await b.newPage({viewport:{width:1180,height:900}});const errs=[];p.on('pageerror',e=>errs.push(String(e)));
let d;const J=(r,o)=>r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(o)});
await p.route('http://viewer.test/**',r=>{const u=new URL(r.request().url());
if(u.pathname==='/work/')return r.fulfill({status:200,contentType:'text/html; charset=utf-8',body:html});
if(u.pathname.endsWith('/works'))return J(r,{status:'ok',scope:'S',revision:'a'.repeat(64),offset:0,total:1,next_offset:null,items:[{id:d.work_id,title:d.title}]});
if(u.pathname.endsWith('/detail'))return J(r,{status:'ok',scope:'S',identity:{work_id:d.work_id,revision:d.revision,run_id:d.run_id},detail:d});
return r.fulfill({status:404,body:''})});
const open=async x=>{d=x;await p.goto('http://viewer.test/work/');await p.locator('.row').click();await p.locator('details').first().waitFor();return p.locator('#app').innerText()};
let x=copy(real);x.overview.documents=[{group:'설계',label:'<b>HLD</b>',path:'/w/1.md'}];let t=await open(x);
for(const w of ['업무 목적','기술적 원인','최종안','남은 과제','시도별 변경점과 판단 이유','기록 상태와 근거','보류 추가'])ok(t.includes(w),w);
ok(t.includes('<b>낮음</b>')&&await p.locator('dd .main b,nav b,.sub span b').count()===0,'text must not become HTML');
ok(await p.locator('nav.docs a').getAttribute('href')==='/w/1.md','link');
ok(!t.includes('BLER')||t.indexOf('업무 목적')<t.indexOf('기록 상태와 근거'),'order');
x=copy(real);x.overview.documents=[{group:'설계',label:'bad',path:'javascript:alert(1)'},{group:'설계',label:'bad',path:'//evil/x'}];await open(x);ok(await p.locator('nav.docs a').count()===0,'bad links dropped');
const zero=copy(real);zero.attempts={status:'ok',items:[],final:null};zero.overview.tries=[];zero.overview.cause='';zero.overview.cause_level='NONE';zero.overview.todo={items:[],more:0,at:'',due:''};t=await open(zero);
ok(t.includes('시도 기록 없음')&&t.includes('미기록'),t);
x=copy(real);x.attempts={status:'partial',items:x.attempts.items.slice(1),final:{state:'UNKNOWN'}};x.overview.status='partial';t=await open(x);ok(t.includes('확인할 수 없습니다')&&t.includes('반영하지 않았습니다')&&!t.includes('보완할 기록'),t);
for(const [l,w] of [['HYPOTHESIS','가설'],['CONFLICT','의견 상충'],['PARTIAL','일부 기록만 반영']]){x=copy(real);x.overview.cause_level=l;ok((await open(x)).includes(w),w)}
for(const bad of ['x',[],{status:'ok'}]){x=copy(real);x.overview=bad;t=await open(x);ok(t.includes('시도 비교')||t.includes('업무 목적'),'bad overview must not break the page')}
x=copy(real);delete x.overview;t=await open(x);ok(t.includes('시도 비교')&&!t.includes('업무 목적'),'old view without overview');
x=copy(real);x.overview.cause='가'.repeat(900);x.overview.symptom='x'.repeat(700);await open(x);await p.setViewportSize({width:360,height:740});ok(await p.evaluate(()=>document.documentElement.scrollWidth<=360),'mobile width');
if(U&&U!=='-')for(const [w,name] of [[1180,'desktop'],[400,'mobile']]){await p.setViewportSize({width:w,height:900});await p.goto(U);await p.locator('.row').first().click();await p.locator('details').first().waitFor();
ok(await p.evaluate(()=>document.documentElement.scrollWidth)<=w,'width');if(S){await p.screenshot({path:S+'/'+name+'.png',fullPage:true});console.log(name,JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('article')].map(e=>[e.className,Math.round(e.getBoundingClientRect().bottom+scrollY)]))),await p.locator('nav.docs a').allInnerTexts())}}
ok(!errs.length,errs.join());console.log('PASS overview browser',n,'checks');await b.close()})().catch(e=>{console.error('FAIL',String(e.message).slice(0,1500));process.exit(1)});
