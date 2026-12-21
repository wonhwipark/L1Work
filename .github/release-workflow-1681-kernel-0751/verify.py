import hashlib,zipfile,json,tempfile,subprocess,sys,os,stat
from pathlib import Path
from publish import updates
with tempfile.TemporaryDirectory() as t:
 root=Path(t)
 for name,(_,ver,asset,digest) in updates.items():
  p=Path(__file__).with_name(asset)
  assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
  with zipfile.ZipFile(p) as q:
   assert not q.testzip()
   for i in q.infolist():assert not stat.S_ISLNK(i.external_attr>>16) and not Path(i.filename).is_absolute() and '..' not in Path(i.filename).parts
  dest=root if name=='l1-fix-workflow' else root/name
  subprocess.run(['unzip','-q',str(p),'-d',str(dest)],check=True)
  k=root/name
  for n,h in json.loads((k/'MANIFEST_SHA256.json').read_bytes()).items():assert hashlib.sha256((k/n).read_bytes()).hexdigest()==h
  m=json.loads((k/'.skill-release.json').read_bytes())
  assert m['archive']==asset and m['version']==ver
 k=root/'work-ledger-kernel';w=root/'l1-fix-workflow'
 subprocess.run([sys.executable,'-m','pytest','-q','tests'],cwd=k,env=dict(os.environ,PYTHONPATH=str(k)),check=True)
 subprocess.run([sys.executable,'-m','pytest','-q','tests/test_intake_fields_v1681.py','tests/test_work_intake.py','tests/test_create_from_text.py','tests/test_issue_tracking_v1641.py','tests/test_viewer_write_route_v1675.py','tests/test_read_contract_v1677.py'],cwd=w,env=dict(os.environ,PYTHONPATH=str(w)+os.pathsep+str(k)),check=True)
