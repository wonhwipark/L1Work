import hashlib,zipfile,json,tempfile,subprocess,sys,os,stat
from pathlib import Path
from publish import asset,digest,old,pins,repo
z=Path(__file__).with_name(asset)
assert hashlib.sha256(z.read_bytes()).hexdigest()==digest
with tempfile.TemporaryDirectory() as t:
 root=Path(t)
 workflow='l1-fix-workflow_v1_6_80_1222.zip'
 subprocess.run(['curl','-fsSL','--retry','4','--retry-all-errors','https://github.com/'+repo+'/releases/download/'+old+'/'+workflow,'-o',str(root/workflow)],check=True)
 assert hashlib.sha256((root/workflow).read_bytes()).hexdigest()==pins[workflow]
 for p,dest in [(z,root/'work-ledger-kernel'),(root/workflow,root)]:
  with zipfile.ZipFile(p) as q:
   assert not q.testzip()
   for i in q.infolist():
    assert not stat.S_ISLNK(i.external_attr>>16) and not Path(i.filename).is_absolute() and '..' not in Path(i.filename).parts
  subprocess.run(['unzip','-q',str(p),'-d',str(dest)],check=True)
 k=root/'work-ledger-kernel'; w=root/'l1-fix-workflow'
 for n,h in json.loads((k/'MANIFEST_SHA256.json').read_bytes()).items():assert hashlib.sha256((k/n).read_bytes()).hexdigest()==h
 assert json.loads((k/'.skill-release.json').read_bytes())['archive']==asset
 subprocess.run([sys.executable,'-m','pytest','-q','tests'],cwd=k,env=dict(os.environ,PYTHONPATH=str(k)),check=True)
 subprocess.run([sys.executable,'-m','pytest','-q','tests/test_work_intake.py','tests/test_create_from_text.py','tests/test_issue_tracking_v1641.py','tests/test_viewer_write_route_v1675.py','tests/test_read_contract_v1677.py'],cwd=w,env=dict(os.environ,PYTHONPATH=str(w)+os.pathsep+str(k)),check=True)
