import hashlib, json, os, shutil, subprocess, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
here=Path(__file__).resolve().parent
def run(*args,**kw):
 subprocess.run(args,check=True,**kw)
def sha(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def record(p):return {'path':p.name,'sha256':sha(p)}
def valid(z):
 with zipfile.ZipFile(z) as q:
  assert q.testzip() is None
  assert len(q.namelist())==len(set(q.namelist()))
  assert all(not n.startswith('/') and '..' not in Path(n).parts for n in q.namelist())
def main():
 with TemporaryDirectory() as tmp:
  os.chdir(tmp)
  head=(here/'head').read_text().strip()
  run('git','clone','--quiet','--filter=blob:none','--no-checkout','https://github.com/wonhwipark/CoWork-Skill-Collab.git','cw')
  work='collab/projects/L1-WORKSPACE-RAG-20261111-001/integration/streams'
  run('git','-C','cw','sparse-checkout','set',work,'collab/ops')
  run('git','-C','cw','checkout','--quiet',head)
  gate=Path('cw/collab/ops/integration_gate.py')
  assert sha(gate)=='f85d2b7394c6370185d0871286c2c29ce4a49019853f1a87ad80964629951076'
  shutil.copytree(Path('cw')/work,'streams')
  streams={p.stem:json.loads(p.read_text()) for p in Path('streams').glob('*.json')}
  assert len(streams)==3
  old=streams['VIEWER_TODAY_ASSISTANT']['artifact']
  prev=streams['VIEWER_WORK_UX']['artifact']
  v=streams['VIEWER_LINUX_SYNC']['artifact']
  run('curl','-fsSL','--retry','3','https://raw.githubusercontent.com/wonhwipark/L1Work/'+old['ref']+'/'+old['path'],'-o',old['path'])
  run('curl','-fsSL','--retry','3','https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261218-viewer-070/'+prev['path'],'-o',prev['path'])
  shutil.copy(here/v['path'],v['path'])
  for item,d in [(old,'legacy'),(prev,'pkg'),(v,'stage')]:
   z=Path(item['path'])
   assert sha(z)==item['sha256']
   valid(z)
   with zipfile.ZipFile(z) as q:q.extractall(d)
  html=here/'L1_Workspace_HTML_071_1218.html'
  assert sha(html)=='9f665e2050d9bd11899dc204c5cd25ff447cdf64e75f6147adb3eec3e63cad0a'
  shutil.copy(html,'stage')
  with open('regression.log','w') as f:
   for script in ['regression.cjs','assistant-client.cjs']:
    run('node',script,cwd='legacy/viewer-wiki-ui/tests',stdout=f)
  with open('cross.log','w') as f:
   run('python3','-B',str(here/'test.py'),stdout=f)
  for name in ['regression.log','cross.log']:print(Path(name).read_text())
  combined=Path('combined.zip')
  with zipfile.ZipFile(combined,'w',compression=8) as out:
   for item in [old,prev,v]:
    with zipfile.ZipFile(item['path']) as q:
     for n in q.namelist():
      if not n.endswith('/'):out.writestr(n,q.read(n))
   out.write(html,html.name)
  meta=dict(schema='COWORK_INTEGRATION_GATE_V1',branch='main',mode='development_candidate',
    work_id=work.split('/')[2],source_base_sha=streams['VIEWER_LINUX_SYNC']['source_base_sha'],
    included_streams=list(streams),candidate=record(combined),checks=[
     dict(type=kind,status='PASS',covers=list(streams),evidence=record(Path(name)))
     for kind,name in [('regression','regression.log'),('cross_stream','cross.log')]])
  Path('integration.json').write_text(json.dumps(meta))
  run('python3',str(gate),'--work-dir','.','--repo-root','cw','--expected-head',head)
if __name__=='__main__':main()
