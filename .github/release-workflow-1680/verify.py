import hashlib,zipfile,json,tempfile,subprocess,sys,os,stat
from pathlib import Path
from publish import asset,digest,old,pins,repo
z=Path(__file__).with_name(asset)
assert hashlib.sha256(z.read_bytes()).hexdigest()==digest
with tempfile.TemporaryDirectory() as t:
 root=Path(t)
 kernel='work-ledger-kernel_v0_7_49_1215.zip'
 subprocess.run(['curl','-fsSL','--retry','4','--retry-all-errors','https://github.com/'+repo+'/releases/download/'+old+'/'+kernel,'-o',str(root/kernel)],check=True)
 assert hashlib.sha256((root/kernel).read_bytes()).hexdigest()==pins[kernel]
 for p,target in [(z,root),(root/kernel,root/'work-ledger-kernel')]:
  with zipfile.ZipFile(p) as q:
   assert not q.testzip()
   for i in q.infolist():
    assert not stat.S_ISLNK(i.external_attr>>16) and not Path(i.filename).is_absolute() and '..' not in Path(i.filename).parts
   q.extractall(target)
 w=root/'l1-fix-workflow'
 for n,h in json.loads((w/'MANIFEST_SHA256.json').read_bytes()).items():assert hashlib.sha256((w/n).read_bytes()).hexdigest()==h
 assert json.loads((w/'.skill-release.json').read_bytes())['archive']==asset
 subprocess.run([sys.executable,'-m','pytest','-q','tests/test_work_intake.py','tests/test_create_from_text.py','tests/test_issue_tracking_v1641.py','tests/test_viewer_write_route_v1675.py','tests/test_read_contract_v1677.py'],cwd=w,env=dict(os.environ,PYTHONPATH=str(w)+os.pathsep+str(root/'work-ledger-kernel')),check=True)
