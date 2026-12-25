"""Check the staged package, run every test module and a clean install before publishing."""
import hashlib,json,os,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath
from publish import asset,digest,version
src=Path(__file__).with_name(asset)
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
check(src.stat().st_size==542299 and sha(src.read_bytes())==digest,'pinned ZIP')
with zipfile.ZipFile(src) as z:
 check(z.testzip() is None,'CRC')
 names=z.namelist()
 check(len(names)==len(set(n.lower() for n in names)),'duplicate')
 for i in z.infolist():
  check(i.filename.startswith('code-analyzer/') and '..' not in PurePosixPath(i.filename).parts and chr(92) not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and not i.is_dir(),'unsafe path')
 d={n.removeprefix('code-analyzer/'):z.read(n) for n in names}
check(len(d)==230,'payload count')
m=json.loads(d['.skill-release.json'])
check(m['version']==version and m['channel']=='stable' and m['release_kind']=='stable' and m['archive']==asset,'release metadata')
check(d['VERSION'].strip().decode()==version,'VERSION')
check(all(json.loads(d['skillsilent/'+k+'.json'])['skill_version']==version for k in ('manifest','contract')),'skillsilent version')
rows=dict((n,h) for h,n in (line.split('  ',1) for line in d['PACKAGE_CONTENTS.sha256'].decode().splitlines()))
check(rows=={n:sha(b) for n,b in d.items() if n!='PACKAGE_CONTENTS.sha256'},'manifest mismatch')
with tempfile.TemporaryDirectory() as t:
 with zipfile.ZipFile(src) as z:z.extractall(t)
 root=Path(t)/'code-analyzer'
 failed=[]
 files=sorted((root/'tests').glob('test_*.py'))
 for f in files:
  with tempfile.TemporaryDirectory() as home:
   env=dict(os.environ,HOME=home,USERPROFILE=home,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONPATH=os.pathsep.join([str(root/'scripts'),str(root)]))
   env.pop('GH_TOKEN',None);env.pop('GITHUB_TOKEN',None)
   r=subprocess.run([sys.executable,'-B',str(f)],cwd=root,env=env,timeout=300,capture_output=True)
   if r.returncode:
    failed.append(f.name);print('FAIL',f.name,r.stderr[-2500:].decode('utf-8','replace'),flush=True)
 print('Module totals',len(files)-len(failed),'PASS',len(failed),'FAIL',failed,flush=True)
 check(not failed,'regression')
 with tempfile.TemporaryDirectory() as home:
  env=dict(os.environ,HOME=home,USERPROFILE=home,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
  r=subprocess.run([sys.executable,'-B',str(root/'install.py'),'--home',home],env=env,capture_output=True,text=True,timeout=300)
  print(r.stdout[-400:],r.stderr[-1500:])
  check(r.returncode==0 and 'INSTALL_OK code-analyzer '+version in r.stdout,'clean install')
  print('CLEAN_INSTALL_PASS',flush=True)
print('STAGED_PACKAGE_VERIFIED',asset,digest,flush=True)
