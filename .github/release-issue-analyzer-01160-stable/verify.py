"""Check the staged package before anything is published. Regression included."""
import hashlib,json,os,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath
from publish import asset,digest,version,name
src=Path(__file__).with_name(asset)
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
check(src.stat().st_size==476200 and sha(src.read_bytes())==digest,'pinned ZIP')
with zipfile.ZipFile(src) as z:
 check(z.testzip() is None,'CRC')
 names=z.namelist()
 check(len(names)==len(set(n.lower() for n in names)),'duplicate')
 for i in z.infolist():
  check(i.filename.startswith('issue-analyzer/') and '..' not in PurePosixPath(i.filename).parts and chr(92) not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and not i.is_dir(),'unsafe path')
 d={n.removeprefix('issue-analyzer/'):z.read(n) for n in names}
check(len(d)==165,'payload count')
m=json.loads(d['.skill-release.json'])
check(m['version']==version and m['skill_version']==version and m['name']==name,'release metadata')
check(m['channel']=='stable' and m['release_kind']=='stable' and m['archive']==asset,'channel')
check(d['VERSION'].strip().decode()==version,'VERSION')
check(all(json.loads(d['skillsilent/'+k+'.json'])['skill_version']==version for k in ('manifest','contract')),'skillsilent version')
rows=dict((n,h) for h,n in (line.split('  ',1) for line in d['PACKAGE_CONTENTS.sha256'].decode().splitlines()))
check(rows=={n:sha(b) for n,b in d.items() if n!='PACKAGE_CONTENTS.sha256'},'manifest mismatch')
check(all(k in d for k in ('scripts/ia_compare.py','scripts/compare_intent.py','tests/test_compare_v01159.py','references/compare.md')),'compare payload')
check(len(json.loads(d['skillsilent/policy.json'])['actions'])==48,'actions')
check('tests/test_cleanup_v01160.py' in d and len(d['SKILL.md'].splitlines())<=100,'cleanup payload')
check('scripts/ia_knowledge_links.py' in d and 'tests/test_knowledge_links_v01157.py' in d,'payload')
with tempfile.TemporaryDirectory() as t:
 with zipfile.ZipFile(src) as z:z.extractall(t)
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
 env.pop('GH_TOKEN',None);env.pop('GITHUB_TOKEN',None)
 subprocess.run([sys.executable,'-B','tests/run_tests.py'],cwd=Path(t)/'issue-analyzer',env=env,check=True)
print('STAGED_PACKAGE_VERIFIED',asset,digest,flush=True)

