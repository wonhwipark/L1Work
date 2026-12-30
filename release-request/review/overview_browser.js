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
const open=async x=>{d=x;await p.goto('about:blank');await p.goto('http://viewer.test/work/');await p.locator('.row').click();if(p.viewportSize().width<960)await p.getByRole('button',{name:'자세히 보기'}).click();await p.locator('details').first().waitFor();return p.locator('#app').innerText()};
let x=copy(real);x.overview.documents=[{group:'설계',label:'<b>HLD</b>',path:'/w/1.md'}];let t=await open(x);
for(const w of ['업무 목적','기술적 원인','기술적 결정','재시험 뒤 기본값 유지','회귀 위험','채택 전','당시 결정, 기록 시점으로 연결','선택 이유','경계 전환도 막음','시점만 옮김','최종안','검증 결과','남은 일','문제','해결','시도별 변경점과 판단 이유','진행 이력','기록 상태','보류 추가'])ok(t.includes(w),w);
ok(t.includes('<b>낮음</b>')&&await p.locator('dd .main b,nav b,.sub span b').count()===0,'text must not become HTML');
ok(await p.locator('nav.docs a').getAttribute('href')==='/w/1.md','link');
ok(!t.includes('BLER')||t.indexOf('문제')<t.indexOf('해결')&&t.indexOf('해결')<t.indexOf('남은 일')&&t.indexOf('남은 일')<t.indexOf('업무 목적')&&t.indexOf('업무 목적')<t.indexOf('기록 상태'),'order');
// glance: state, one conclusion, next step, in every state
const G=async(f,items,o={})=>{x=copy(real);Object.assign(x.attempts.final,{warnings:[]},f);if(items)Object.assign(x.attempts.items.find(r=>r.number===x.attempts.final.number),items);Object.assign(x.overview,{status:'ok'},o);await open(x);return p.locator('.glance').innerText()};
let g=await G({state:'ADOPTED',result:'PASS',fix:'긴 수정'},0,{headline:'짧은 결론',todo:{items:['없음'],more:0,at:'',due:''}});ok(g.includes('최종안 확정')&&g.includes('시험 통과')&&g.includes('짧은 결론')&&!g.includes('긴 수정')&&g.includes('남은 일')&&await p.locator('.glance.good').count()===1,g);
ok(await p.locator('.glance.run').count()===0,g);
g=await G({state:'ADOPTED',result:'PASS'},0,{headline:'짧은 결론',todo:{items:['회귀 시험'],more:0,at:'',due:''}});ok(g.includes('할 일 남음')&&g.includes('회귀 시험')&&await p.locator('.glance.good').count()===0&&await p.locator('.glance.run').count()===1,g);
g=await G({state:'ADOPTED',result:'PASS',fix:'긴 수정'},0,{headline:''});ok(g.includes('긴 수정'),g);
g=await G({state:'ADOPTED',result:'PASS',warnings:['설계 변경']});ok(g.includes('확인 필요')&&await p.locator('.glance.good').count()===0,g);
g=await G({state:'ADOPTED',result:'NONE'});ok(g.includes('확인 필요')&&g.includes('시험 전'),g);
g=await G({state:'CANDIDATE',result:'PASS',fix:'후보안'});ok(g.includes('채택 결정 대기')&&g.includes('후보안'),g);
g=await G({state:'NONE',result:'FAIL',fix:'방법'},{result:'FAIL',reason:'또 겹침'});ok(g.includes('아직 해결 안 됨')&&g.includes('또 겹침')&&!g.includes('방법'),g);
g=await G({state:'NONE',result:'NONE',fix:'방법'});ok(g.includes('진행 중')&&g.includes('시험 전'),g);
g=await G({state:'ADOPTED',result:'PASS'},0,{status:'partial',headline:'<b>x</b>'});ok(g.includes('일부 기록 제외')&&g.includes('<b>x</b>'),g);
x=copy(real);x.overview.documents=[{group:'설계',label:'bad',path:'javascript:alert(1)'},{group:'설계',label:'bad',path:'//evil/x'}];await open(x);ok(await p.locator('nav.docs a').count()===0,'bad links dropped');
const zero=copy(real);zero.attempts={status:'ok',items:[],final:null};zero.overview.tries=[];zero.overview.cause='';zero.overview.cause_level='NONE';zero.overview.todo={items:[],more:0,at:'',due:''};t=await open(zero);
ok(t.includes('시도 전')&&t.includes('미기록'),t);
x=copy(real);x.attempts={status:'partial',items:x.attempts.items.slice(1),final:{state:'UNKNOWN'}};x.overview.status='partial';t=await open(x);ok(t.includes('결론 확인 불가')&&t.includes('반영하지 않았습니다')&&!t.includes('보완할 기록'),t);
for(const [l,w] of [['HYPOTHESIS','가설'],['CONFLICT','의견 상충'],['PARTIAL','일부 기록만 반영']]){x=copy(real);x.overview.cause_level=l;ok((await open(x)).includes(w),w)}
for(const bad of ['x',[],{status:'ok'}]){x=copy(real);x.overview=bad;t=await open(x);ok(t.includes('시도 비교')||t.includes('업무 목적'),'bad overview must not break the page')}
x=copy(real);x.overview.decisions={items:[{text:'<b>결정</b>',reason:'',at:'bad'},{text:''}],more:2,conflict:true};x.overview.reason='';x.overview.todo={items:['없음'],more:0,at:'',due:''};t=await open(x);
ok(t.includes('<b>결정</b>')&&t.includes('이전 결정 2건')&&t.includes('같은 논점에 결정이 여러 건')&&/남은 일\s*없음/.test(t)&&/보완할 기록.*선택 이유/.test(t),t);
x=copy(real);delete x.overview.decisions;delete x.overview.reason;t=await open(x);ok(!t.includes('기술적 결정')&&t.includes('업무 목적'),'0.7.7 answer');
x=copy(real);delete x.overview;t=await open(x);ok(t.includes('시도 비교')&&!t.includes('업무 목적'),'old view without overview');
// help: static, closable in three ways, Work page untouched
for(const w of [1180,360]){await p.setViewportSize({width:w,height:740});await open(copy(real));const was=await p.locator('#app').innerText();ok(!await p.locator('#help').isVisible(),'closed at first');
for(const close of [()=>p.locator('#help-close').click(),()=>p.keyboard.press('Escape'),()=>p.mouse.click(4,370)]){await p.locator('#help-open').click();const h=await p.locator('#help').innerText();for(const t of ['l1-fix-workflow','work-ledger-kernel','업무 원장','읽기만 함','l1sw-dev-log-analyzer-plus','code-fix','l1-github','l1-knowledge-updater','확인 중','skill-updater','job-list'])ok(h.includes(t),t);
ok(await p.evaluate(()=>{const e=document.querySelector('#help');return e.scrollWidth<=e.clientWidth&&[...e.querySelectorAll('.flow li')].every(x=>x.scrollWidth<=x.clientWidth+1)}),'help fits '+w);await close();ok(!await p.locator('#help').isVisible(),'closes')}
ok(await p.locator('#app').innerText()===was,'page unchanged');await p.locator('#help-open').click();if(w>960){await p.keyboard.press('Escape');continue}await p.goBack();await p.locator('.row').waitFor({timeout:4000}).catch(async e=>{console.log(w,p.url(),await p.evaluate(()=>[document.querySelector('#app').outerHTML.slice(0,600),history.length,document.visibilityState]));throw e});ok(!await p.locator('#help').isVisible(),'back closes help')}
await p.setViewportSize({width:1180,height:900});
x=copy(real);x.overview.cause='가'.repeat(900);x.overview.symptom='x'.repeat(700);x.overview.headline='';x.attempts.final.fix='긴 문장 '.repeat(60);x.overview.todo.items=['할 일 '.repeat(60)];await open(x);await p.setViewportSize({width:360,height:740});ok(await p.evaluate(()=>document.querySelector('.glance').getBoundingClientRect().bottom+scrollY<=640),'glance fits one phone screen');ok(await p.evaluate(()=>document.documentElement.scrollWidth<=360),'mobile width');
x=copy(real);x.overview.symptom='';x.overview.goal='목적 문장';await p.setViewportSize({width:1366,height:650});await open(x);g=await p.locator('.glance').innerText();ok(/목적\s*목적 문장/.test(g)&&!g.includes('문제'),g);
x.overview.goal='';await open(x);ok((await p.locator('.glance').innerText()).includes('현상 미기록'),'nothing guessed');
for(const [w,h,cols] of [[1366,650,2],[1920,950,3]]){await p.setViewportSize({width:w,height:h});await open(copy(real));const B=await p.evaluate(()=>({next:document.querySelector('.next').getBoundingClientRect().bottom,xs:new Set([...document.querySelectorAll('.body>div')].map(e=>Math.round(e.getBoundingClientRect().left))).size,open:document.querySelector('.log details').open,sw:document.documentElement.scrollWidth}));ok(B.next<=h&&B.xs===cols&&B.open&&B.sw<=w,JSON.stringify(B))}
await p.setViewportSize({width:390,height:844});d=copy(real);await p.goto('about:blank');await p.goto('http://viewer.test/work/');const len=await p.evaluate('history.length');await p.locator('.row').click();await p.locator('.inline .glance').waitFor();ok(await p.locator('#app').getAttribute('data-view')==='list'&&await p.evaluate('history.length')===len&&await p.locator('.row').getAttribute('aria-expanded')==='true','opens in place');
await p.locator('.row').click();ok(await p.locator('.inline').count()===0,'closes');await p.locator('.row').click();await p.getByRole('button',{name:'자세히 보기'}).click();await p.locator('.pane .glance').waitFor();ok(!await p.locator('.log details').first().evaluate(e=>e.open),'history folded on a phone');await p.goBack();await p.locator('.inline .glance').waitFor();ok(true,'back opens the same summary');
await p.evaluate(()=>L1Workspace.clear());ok(await p.locator('#app').innerText()==='','clear');
if(U&&U!=='-')for(const [w,name] of [[1180,'desktop'],[400,'mobile']]){await p.setViewportSize({width:w,height:900});await p.goto(U);await p.locator('.row').first().click();await p.locator('details').first().waitFor();
ok(await p.evaluate(()=>document.documentElement.scrollWidth)<=w,'width');if(S){await p.screenshot({path:S+'/'+name+'.png',fullPage:true});console.log(name,JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('article')].map(e=>[e.className,Math.round(e.getBoundingClientRect().bottom+scrollY)]))),await p.locator('nav.docs a').allInnerTexts())}}
ok(!errs.length,errs.join());console.log('PASS overview browser',n,'checks');await b.close()})().catch(e=>{console.error('FAIL',String(e.message).slice(0,1500));process.exit(1)});
