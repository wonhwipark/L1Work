"""Add one new skill to the public index and republish Latest. Carries every other asset over."""
import hashlib,json,subprocess,tempfile,zipfile,shutil,sys,os
from pathlib import Path
repo='wonhwipark/L1Work'
old='public-skills-20261223-issue-analyzer-01158'
tag='public-skills-20261223-job-list-0440'
name='job-list'
version='0.4.40'
asset='job-list_v0_4_40_1223.zip'
digest='93f1f97b2c174ffcf96252ea2bd745ee478709c3cad397bc5266d2964cffa15d'
pins={"L1_Workspace_HTML_071_1218.html":"9f665e2050d9bd11899dc204c5cd25ff447cdf64e75f6147adb3eec3e63cad0a","SHA256SUMS":"48fdde8a4ac8eaef8b7ab07f62181007118a68f6158c0878305a1f57096871f2","SKILL_UPDATER_INSTALL.md":"0b92c2dcfd4866a9947098403a90eec358b58d6d59002f413b164cd7ad9026e4","autotask-builder_v0_4_24_0918.zip":"0f2765d6d779dedb42dc5fb1d2c379d3f5587f3b056646a4bd40ab1d547be698","cl-ait-dev-orchestrator_v0_1_11_0919.zip":"a8db8a7878cde2e69d386b76e7f183cc7345ead6d1229c114e02c3aa9fc9554d","code-analyzer_v0_15_4_1119.zip":"11e1da15ee12e750c3652190c348a7fc8e31aa1741876e3c06bc0af3413b16af","code-fix_v0_4_19_20260928.zip":"f170df1e3a538249c9ceb14249d37f00c6a486da81e40f7ac29b84a4ba3e2944","doc-converter_v0_2_26_1117.zip":"b0ebd0aa4d771adc30648ab2bce23a3c1648e408984bedb36d0e3da45108312c","hld-code-compare_v0_10_15_0825.zip":"c02296c33b8eadf77b2febe826f542a6c42572e3fc2b40b6fd621ea6deb501e3","hld-code-implement_v0_5_14_0815.zip":"26cd3dae17f2359a4e202d9be69d00bbf32fd8f994506cfa2ff248c2a875abf9","hld-composer_v0_4_32_1008.zip":"baf21608d99453696959bacd864991ec010a6c2a276cb2c3f96f9a375f31ead0","job-list_v0_4_39_1128.zip":"9d4fd7c31555080df50ce0b7fda728f81f37ad9ca26baf1fd52faf5c0ce03d84","l1-cleanup_v0_13_8_1212.zip":"417a5f8072b53f4107c1faf2c665a7d9b8eb339853c07fd33c4df7255107d36c","l1-defect_v0_1_2.zip":"21ab83b425632624b2cfc5e54f4d22d50cb5e3728dbe815017669217f5545d4b","l1-fix-workflow_v1_6_81_1222.zip":"62b8301c04a00d17f5d2d72b6a59503ba529a9137ab8ba3b229d7f5ada69730b","l1-fla_v0_3_47_1029.zip":"0bbac5f3692fc91e2c91087abd8f45ed41746162a5ec8ee38db2b7aa4ae800d2","l1-knowledge-manager_v0_5_4_0830.zip":"da4a43694d7eb52dfda56293d12da98cd647a8a6b33735ad3c940dfc77e87280","l1-study-runner_v0_2_13_0901.zip":"0cb2b93e6c9568821cf9249b348bd3c7eab9fa958482ab9120f30f283ccaa9b7","l1-workspace-viewer_v0_7_1_1218.zip":"e58edf56ca329a3ae863e38cf3174542f437d2bb1f7d30312004333048429826","skill-index.json":"bd34a2eb4f120a8f9befcbde78f063b2845724bad0afe73bc3bd8d24a4479bca","skill-updater_v0_5_45_1212.zip":"bb60d74231ee1d6beccd302c59fbf85591f91126a0a2de50716ca5ee2fa7d6cd","work-ledger-kernel_v0_7_51_1222.zip":"68f83a3331566fda124ee2aa70d022d9251b9114c01627ef614d52d5dc8a4e80","issue-analyzer_v0_11_58_1223.zip":"4ee62f38b4a8a0dc65b314c8c8d9421b5b6815fb434fa9a6ad260d64817cd00b"}
def run(*args):
 return subprocess.check_output(['gh',*args],text=True).strip()
def get(path):
 return json.loads(run('api','repos/'+repo+'/releases/'+path))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
def match(meta,expected):
 check({a['name']:a['digest'] for a in meta['assets']}=={n:'sha256:'+v for n,v in expected.items()},'asset drift')
def prepare(d,z):
 check(sha(z/asset)==digest,asset+' digest')
 for n,h in pins.items():check(sha(d/n)==h,n)
 p=d/'skill-index.json'
 idx=json.loads(p.read_bytes())
 skills=idx['skills']
 check(idx['schema_version']==1 and len(skills)==19,'unexpected index')
 check({i['asset'] for i in skills.values()}=={n for n in pins if n.endswith('.zip')},'index set')
 for i in skills.values():check(i['sha256'].lower()==pins[i['asset']],'index digest')
 check(skills[name]['version']=='0.4.39' and skills[name]['asset']=='job-list_v0_4_39_1128.zip','job-list base entry')
 (d/skills[name]['asset']).unlink()
 check(asset not in pins and not (d/asset).exists(),'asset already present')
 shutil.copyfile(z/asset,d/asset)
 skills[name]=dict(version=version,revision=1,channel='stable',asset=asset,sha256=digest)
 check(len(skills)==19,'index count')
 for f in d.glob('*.zip'):
  with zipfile.ZipFile(f) as q:check(q.testzip() is None,f.name)
 for key in ('tag','tag_name','release_tag'):
  if idx.get(key)==old:idx[key]=tag
 p.write_text(json.dumps(idx,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 files=sorted(d.iterdir())
 (d/'SHA256SUMS').write_text(''.join(sha(f)+'  '+f.name+'\n' for f in files if f.name!='SHA256SUMS'))
 return {f.name:sha(f) for f in files}
def main(z):
 check(not run('api','--paginate','repos/'+repo+'/releases?per_page=100','--jq','.[] | select(.tag_name=="'+tag+'") | .id'),'existing release or draft')
 check(not run('api','repos/'+repo+'/git/matching-refs/tags/'+tag,'--jq','.[].ref'),'existing tag')
 check(json.loads(run('api','repos/'+repo))['visibility']=='public','visibility')
 check(os.environ.get('GITHUB_REF')=='refs/heads/release/job-list-0440-stable-20261223' and os.environ.get('GITHUB_REPOSITORY')==repo,'branch scope')
 check(not run('api','--paginate','repos/'+repo+'/releases?per_page=100','--jq','.[] | .assets[] | select(.name=="'+asset+'") | .id'),'existing asset')
 base=get('latest')
 check(base['tag_name']==old and not base['prerelease'],'latest changed')
 match(base,pins)
 with tempfile.TemporaryDirectory() as t:
  d=Path(t)
  run('release','download',old,'-R',repo,'-D',t)
  expected=prepare(d,z)
  check(len(expected)==23,'asset count')
  notes='Linux Job List v0.4.40: one fixed read-only Issue Analyzer core-drift diagnostic Job; one attempt per preserved installation, retry zero, durable receipt, no model call, no target code execution or modification. Isolated regression 24 PASS and Skill Updater 0.5.45 install/reinstall hook PASS on synthetic v0.11.52. Actual host installation, cron, MCP E2E and independent review POST_RELEASE_PENDING. Prior job-list v0.4.39 remains available in preceding Release. Only job-list index entry replaced; other assets preserved. SHA-256 '+digest
  run('release','create',tag,'-R',repo,'--draft','--target',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'--title','L1 Skills - Job List 0.4.40 - one-shot read-only core drift diagnosis','--notes',notes,*map(str,sorted(d.iterdir())))
  draft=next(x for x in json.loads(run('api','repos/'+repo+'/releases?per_page=100')) if x['tag_name']==tag)
  check(draft['draft'] and not draft['prerelease'],'draft state')
  match(draft,expected)
  with tempfile.TemporaryDirectory() as readback:
   run('release','download',tag,'-R',repo,'-D',readback)
   check({p.name:sha(p) for p in Path(readback).iterdir()}==expected,'remote draft bytes')
  check(get('latest')['id']==base['id'],'latest changed')
  run('release','edit',tag,'-R',repo,'--draft=false','--prerelease=false','--latest')
  published=get('latest')
  check(published['tag_name']==tag and not published['prerelease'] and not published['draft'],'readback')
  match(published,expected)
  with tempfile.TemporaryDirectory() as public:
   for n in ('skill-index.json','SHA256SUMS',asset):
    target=Path(public)/n
    subprocess.run(['curl','-fsSL','--retry','5','--retry-all-errors','--max-time','60','-o',str(target),'https://github.com/'+repo+'/releases/latest/download/'+n],check=True)
    check(sha(target)==expected[n],n+' public readback')
    print('PUBLIC_DOWNLOAD_PASS',n,expected[n],flush=True)
  carried={k:v for k,v in expected.items() if k in pins and k not in ('skill-index.json','SHA256SUMS')}
  check(carried=={k:v for k,v in pins.items() if k not in ('skill-index.json','SHA256SUMS','job-list_v0_4_39_1128.zip')},'carried asset drift')
  print('CARRIED_UNCHANGED',len(carried),flush=True)
  print('RELEASE_VERIFIED',published['html_url'],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
