import os,zipfile,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).parent
u=next(x for x in json.loads((here/'request.json').read_bytes())['updates'] if x['skill']=='l1-workspace-viewer')
z=here/u['zip']
assert hashlib.sha256(z.read_bytes()).hexdigest()==u['sha256']
with zipfile.ZipFile(z) as archive:
 html=archive.read(next(n for n in archive.namelist() if n.endswith('/dist/work/index.html')))
 main=archive.read(next(n for n in archive.namelist() if n.endswith('/dist/index.html') and '/work/' not in n))
assert hashlib.sha256(main).hexdigest()=='1c8324e284821f7116752b267f892b9de8a8656f42899bc3d4966e329179830a','main HTML differs from 0.7.1'
assert b'mockRead' not in html
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME_BIN'])
 p=b.new_page()
 p.set_default_timeout(7000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 def handle(route):
    if route.request.url in ('https://viewer.test/work/','http://viewer.test/work/'):
        route.fulfill(status=200,content_type='text/html; charset=utf-8',body=html)
    else:route.abort()
 p.route('**/*',handle)
 p.add_init_script("""window.fixture={mode:'ok',scope:'A',rev:1};
 const data=Array.from({length:164},(_,i)=>({id:'TEST-'+(i+1),title:'Work '+(i+1),ops:{urgent:i%2===0}}));
 window.fetch=async path=>{
 const url=new URL(path),args=url.searchParams,{mode,scope,rev}=fixture;
 const send=(obj,status=200)=>new Response(JSON.stringify(obj),{status,headers:{'Content-Type':'application/json'}});
 if(mode==='denied')return send({status:'denied'},403);
 if(mode==='slow')await new Promise(r=>setTimeout(r,500));
 if(url.pathname==='/work/api/works'){
  const offset=+args.get('offset'),q=args.get('q');
  let rows=data.filter(x=>x.title.includes(q)&&(args.get('focus')==='all'||x.ops.urgent));
  if(rev===2)rows.reverse();
  return send({scope,status:'ok',offset,revision:String(rev).repeat(64),total:rows.length,
    next_offset:offset+50<rows.length?offset+50:null,items:rows.slice(offset,offset+50),stats:{urgent:82}});
 }
 if(url.pathname!=='/work/api/detail')throw Error('unexpected path');
 if(mode==='unbound')return send({status:'unbound'});
 const identity={work_id:args.get('work_id'),run_id:'run1',revision:'rev1'};
 return send({scope,status:'ok',identity,detail:{...identity,status:'ok',title:'Selection',events:[],evidence:[],workflow_refs:[]}});
 };""")
 p.goto('http://viewer.test/work/')
 p.wait_for_function("document.querySelectorAll('.row').length===50 && !window.isSecureContext")
 assert not errors,errors
 print('PASS plain http origin without randomUUID')
 p.goto('https://viewer.test/work/')
 def check(expr):p.wait_for_function(expr)
 def click(t):p.get_by_role('button',name=t,exact=True).click()
 check("document.querySelectorAll('.row').length===50")
 click('다음 →')
 p.locator('[data-work="TEST-51"]').click()
 check("document.querySelector('h1')?.textContent==='Selection'")
 p.evaluate('history.back()')
 check("document.querySelector('.selected')?.dataset.work==='TEST-51'")
 p.evaluate("fixture.rev=2")
 click('새로고침')
 check("document.querySelector('.selected')?.dataset.work==='TEST-51' && document.querySelector('.pager').textContent.includes('3 페이지')")
 p.fill('#search','Work 164');click('검색')
 check("document.querySelectorAll('.row').length===1")
 p.evaluate("fixture.mode='unbound'")
 p.locator('.row').first.click()
 check("document.querySelector('.warn')?.textContent.includes('실행 ID')")
 p.evaluate("fixture.mode='ok';history.back()")
 check("document.querySelector('#search')?.value==='Work 164'")
 p.evaluate("fixture.mode='slow';refreshWork();fixture.mode='denied';refreshWork()")
 p.wait_for_timeout(800)
 check("!document.querySelector('.row') && document.body.innerText.includes('접근 권한')")
 p.evaluate("fixture.mode='ok'");click('다시 확인')
 check("document.querySelector('.row')!==null")
 p.evaluate("fixture.scope='B';window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
 check("!document.querySelector('.row') && document.body.innerText.includes('접근 권한')")
 p.set_viewport_size({'width':360,'height':740});click('다시 확인')
 check("!!document.querySelector('.row') && document.body.scrollWidth<=360")
 p.evaluate('window.L1Workspace.clear()')
 assert not p.locator('#app').inner_text() and not errors,errors
 print('PASS packaged Work on Chrome, main HTML = 0.7.1, http and https, synthetic responses, navigation, denied, stale, mobile, logout')
 b.close()
