import sys,tempfile,subprocess,json,os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=next(Path("stage").glob("l*1218"))
r=root/'releases/0.7.1'
sys.path.insert(0,str(r/'integration'))
from dashboard_sync import tick
from workspace_api import dispatch
class Host:
 audience='group'
 destination='mock'
 data=None
 n=0
 title='한글 <script>'
 complete=True
 access=True
 lost=False
 def __init__(self):self.kernel=self
 def authorized(self):return self.access
 def export_grant(self):return dict(allowed=True,export_approved=self.access,scope='A',audience='group',complete=self.complete,work_ids=['W'+str(i) for i in range(201)],fields=['title','state'])
 def work_list(self,**kw):return dict(ok=True,partial=False,items=[dict(work_id=i,title=self.title,jira_ids=['SECRET']) for i in self.export_grant()['work_ids']])
 def read(self):return (str(self.n) if self.n else None,self.data)
 def create_or_replace(self,rev,b):
  assert self.read()[0]==rev
  self.n+=1;self.data=b
  if self.lost:raise TimeoutError
def blocked(fn):
 try:fn()
 except (TimeoutError,ValueError):return
 raise AssertionError
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)
 def install(p):
  return json.loads(subprocess.check_output([sys.executable,'-B',p/'install.py','--dest',t/'s/l1-workspace-viewer','--entry',t/'e/l1-workspace-viewer']))
 old=next(Path('pkg').glob('l*'))
 assert install(old)['installed_version']=='0.7.0'
 assert not install(root)['reused'] and install(root)['reused']
 assert (t/'s/l1-workspace-viewer/releases/0.7.0/dist/index.html').is_file()
 print('PASS installer upgrade/reuse and prior version retained')
 h=Host()
 assert tick(h,t,100)=='PUBLISHED' and b'W200' in h.data and b'<script>' not in h.data and b'SECRET' not in h.data
 assert tick(h,t,200)=='UNCHANGED'
 h.title='Updated'
 assert tick(h,t,250)=='WAIT'
 h.complete=False;blocked(lambda:tick(h,t,450));h.complete=True
 h.access=False;blocked(lambda:tick(h,t,455));h.access=True
 h.lost=True;blocked(lambda:tick(h,t,460))
 assert tick(h,t,500)=='RECOVERED' and h.n==2
 h.data=b'other';blocked(lambda:tick(h,t,850));assert h.n==2
 print('PASS export 201, escaping, allowlist, unchanged, throttle, partial, denied, lost ACK, drift')
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or '/usr/bin/chromium',args=['--no-sandbox'])
 for width in [1366,390,320]:
  p=browser.new_page(viewport={'width':width,'height':800})
  p.set_default_timeout(3500)
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(next(Path('stage').glob('*.html')).resolve().as_uri())
  p.evaluate('workspaceChecks()')
  assert 'T8 PASS' in p.locator('dialog').inner_text() and 'FAIL' not in p.locator('dialog').inner_text(),p.locator('dialog').inner_text()
  h=Host();mode='live'
  def route(req):
   url=req.request.url
   if '/api/' not in url:return req.fulfill(content_type='text/html',body=(r/'dist/index.html').read_text())
   if mode=='deny':return req.fulfill(status=403)
   if mode=='fail':return req.fulfill(status=503)
   if '/api/detail' in url:
    identity=dict(work_id='W0',run_id='run',revision='r1')
    return req.fulfill(json=dict(status='ok',scope='A',identity=identity,detail=dict(**identity,status='ok',title=h.title,events=[],workflow_refs=[],evidence=[])))
   code,headers,body=dispatch(h.kernel,h.export_grant,None,method='GET',resource='works',query_string=url.partition('?')[2])
   return req.fulfill(status=code,headers=dict(headers),body=body)
  p.add_init_script('const orig=window.setInterval;window.setInterval=(f,d)=>d===60000?(window.checkUpdates=f,1):orig(f,d)')
  p.route('**/*',route);p.goto('https://mock.invalid/dashboard/')
  p.wait_for_selector('[data-work="W0"]')
  assert p.locator('[data-work]').count()==50
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  h.title='NEW';p.evaluate('checkUpdates()');p.wait_for_selector('text=NEW');p.wait_for_function("document.querySelector('#sync-state').textContent.includes('자동')")
  mode='fail';p.evaluate('checkUpdates()');assert '이전 화면' in p.inner_text('#sync-state')
  mode='live';p.evaluate('checkUpdates()')
  p.locator('[data-work="W0"]').click();p.wait_for_selector('#live-detail h1')
  h.title='DETAIL2';p.evaluate('checkUpdates()');assert '새 기록' in p.inner_text('#sync-state')
  p.click('#sync-now');p.wait_for_selector('#live-detail h1:text-is("DETAIL2")')
  mode='deny';p.evaluate('checkUpdates()');assert 'DETAIL2' not in p.inner_text('body')
  assert not errors,errors
  print('PASS Chromium',width,'offline 8/8, live API, revision refresh, outage/recovery, detail notice, ACL purge')
  p.close()
 browser.close()
