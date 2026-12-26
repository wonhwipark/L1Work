"""Check the staged package and require no new test failure compared with 1.6.81."""
import hashlib,json,os,stat,subprocess,sys,tempfile,zipfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path,PurePosixPath
from publish import asset,digest,version,old_asset,pins,repo,old
src=Path(__file__).with_name(asset)
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
check(src.stat().st_size==814691 and sha(src.read_bytes())==digest,'pinned ZIP')
def safe(path,top):
 with zipfile.ZipFile(path) as z:
  check(z.testzip() is None,'CRC')
  names=z.namelist()
  check(len(names)==len(set(n.lower() for n in names)),'duplicate')
  for i in z.infolist():
   check((top is None or i.filename.startswith(top)) and '..' not in PurePosixPath(i.filename).parts and not i.filename.startswith('/') and chr(92) not in i.filename and not stat.S_ISLNK(i.external_attr>>16),'unsafe path '+i.filename)
safe(src,'l1-fix-workflow/')
def fetch(name,dest):
 subprocess.run(['curl','-fsSL','--retry','5','--retry-all-errors','-o',str(dest),'https://github.com/'+repo+'/releases/download/'+old+'/'+name],check=True)
 check(sha(dest.read_bytes())==pins[name],'pinned download '+name)
def extract(path,dest):
 subprocess.run(['unzip','-q',str(path),'-d',str(dest)],check=True)
with tempfile.TemporaryDirectory() as t:
 root=Path(t)
 kernel='work-ledger-kernel_v0_7_51_1222.zip'
 fetch(kernel,root/kernel);fetch(old_asset,root/old_asset)
 safe(root/kernel,None)
 extract(src,root/'new');extract(root/old_asset,root/'old')
 extract(root/kernel,root/'new'/'work-ledger-kernel');extract(root/kernel,root/'old'/'work-ledger-kernel')
 new=root/'new'/'l1-fix-workflow';prev=root/'old'/'l1-fix-workflow'
 manifest=json.loads((new/'MANIFEST_SHA256.json').read_bytes())
 files={p.relative_to(new).as_posix() for p in new.rglob('*') if p.is_file()}
 check(files-{'MANIFEST_SHA256.json'}==set(manifest),'manifest set')
 check(all(sha((new/n).read_bytes())==h for n,h in manifest.items()),'manifest digest')
 meta=json.loads((new/'.skill-release.json').read_bytes())
 check(meta['version']==version and meta['channel']=='stable' and meta['release_kind']=='stable' and meta['archive']==asset,'release metadata')
 check((new/'VERSION').read_text().strip()==version,'VERSION')
 def run_all(skill,label):
  def one(f):
   with tempfile.TemporaryDirectory() as home:
    xml=Path(home)/'r.xml'
    env=dict(os.environ,HOME=home,USERPROFILE=home,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONPATH=str(skill)+os.pathsep+str(skill.parent/'work-ledger-kernel'))
    env.pop('GH_TOKEN',None);env.pop('GITHUB_TOKEN',None)
    try:
     subprocess.run([sys.executable,'-B','-m','pytest','-q','-p','no:cacheprovider','--junitxml',str(xml),str(f)],cwd=skill,env=env,timeout=240,capture_output=True)
     cases=ET.parse(xml).getroot().iter('testcase')
     passed,failed=0,set()
     for c in cases:
      if any(x.tag in ('failure','error') for x in c):failed.add(f.name+'::'+c.get('name',''))
      elif not any(x.tag=='skipped' for x in c):passed+=1
     return passed,failed
    except (subprocess.TimeoutExpired,OSError,ET.ParseError):
     return 0,{f.name+'::<no-result>'}
  files=sorted((skill/'tests').glob('test_*.py'))
  with ThreadPoolExecutor(max_workers=4) as ex:res=list(ex.map(one,files))
  passed=sum(r[0] for r in res);failed=set().union(*[r[1] for r in res])
  print(label,'files',len(files),'passed',passed,'failed',len(failed),flush=True)
  return failed
 f_old=run_all(prev,'BASELINE_1_6_81');f_new=run_all(new,'CANDIDATE_1_6_83')
 fresh=sorted(f_new-f_old)
 print('NEW_FAILURES',len(fresh),fresh[:20],flush=True)
 print('FIXED',len(f_old-f_new),sorted(f_old-f_new)[:10],flush=True)
 check(not fresh,'new test failure')
 check(not any(n.startswith('test_followup_due') for n in f_new),'new feature test failed')
print('STAGED_PACKAGE_VERIFIED',asset,digest,flush=True)
