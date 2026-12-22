"""Check the staged package before anything is published. Regression included."""
import hashlib,json,os,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath
from publish import asset,digest,version,name
src=Path(__file__).with_name(asset)
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
check(src.stat().st_size==330390 and sha(src.read_bytes())==digest,'pinned ZIP')
with zipfile.ZipFile(src) as z:
 check(z.testzip() is None,'CRC')
 names=z.namelist()
 check(len(names)==len(set(n.lower() for n in names)),'duplicate')
 for i in z.infolist():
  check(i.filename.startswith('job-list_v0_4_40/') and '..' not in PurePosixPath(i.filename).parts and chr(92) not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and not i.is_dir(),'unsafe path')
 d={n.removeprefix('job-list_v0_4_40/'):z.read(n) for n in names}
check(len(d)==61,'payload count')
m=json.loads(d['.skill-release.json'])
check(m['version']==version and m['name']==name,'release metadata')
check(m['channel']=='stable' and m['release_kind']=='stable' and m['archive']==asset,'channel')
check(d['VERSION'].strip().decode()==version,'VERSION')
check(json.loads(d['requests/one-shot-jobs.json'])['jobs']==[dict(job_id='JOB-20261223-IA-CORE-DRIFT-V0440-01',profile='skill-core-drift-diagnose-linux',platform='linux',priority=65,expires_at='2027-01-22T23:59:59+09:00',params={})],'single request')
rows=dict((n,h) for h,n in (line.split('  ',1) for line in d['PACKAGE_CONTENTS.sha256'].decode().splitlines()))
check(rows=={n:sha(b) for n,b in d.items() if n!='PACKAGE_CONTENTS.sha256'},'manifest mismatch')
check('scripts/skill_core_drift_linux_job.py' in d and 'tests/test_drift_once.py' in d,'payload')
with tempfile.TemporaryDirectory() as t:
 with zipfile.ZipFile(src) as z:z.extractall(t)
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
 env.pop('GH_TOKEN',None);env.pop('GITHUB_TOKEN',None)
 subprocess.run([sys.executable,'-B','tests/test_drift_once.py'],cwd=Path(t)/'job-list_v0_4_40',env=env,check=True)
print('STAGED_PACKAGE_VERIFIED',asset,digest,flush=True)
