"""Update the indexed Issue Analyzer and republish Latest. Carries every other asset over."""
import hashlib,json,subprocess,tempfile,zipfile,shutil,sys
from pathlib import Path
repo='wonhwipark/L1Work'
old='public-skills-20261227-job-list-0454'
tag='public-skills-20261227-issue-analyzer-01159'
name='issue-analyzer'
version='0.11.59'
asset='issue-analyzer_v0_11_59_1227.zip'
digest='f833ddec65170d4f465c593f5b14d5f4f5d82739826beb43322c2f01ff4eaf6f'
pins={"autotask-builder_v0_4_24_0918.zip":"0f2765d6d779dedb42dc5fb1d2c379d3f5587f3b056646a4bd40ab1d547be698","cl-ait-dev-orchestrator_v0_1_11_0919.zip":"a8db8a7878cde2e69d386b76e7f183cc7345ead6d1229c114e02c3aa9fc9554d","code-analyzer_v0_15_11_1226.zip":"81f0c8da60a7cb505eb2dd240017b4dfadac72986fa98d425a23d8b44520ded1","code-fix_v0_4_19_20260928.zip":"f170df1e3a538249c9ceb14249d37f00c6a486da81e40f7ac29b84a4ba3e2944","doc-converter_v0_2_26_1117.zip":"b0ebd0aa4d771adc30648ab2bce23a3c1648e408984bedb36d0e3da45108312c","hld-code-compare_v0_10_15_0825.zip":"c02296c33b8eadf77b2febe826f542a6c42572e3fc2b40b6fd621ea6deb501e3","hld-code-implement_v0_5_14_0815.zip":"26cd3dae17f2359a4e202d9be69d00bbf32fd8f994506cfa2ff248c2a875abf9","hld-composer_v0_4_32_1008.zip":"baf21608d99453696959bacd864991ec010a6c2a276cb2c3f96f9a375f31ead0","issue-analyzer_v0_11_58_1223.zip":"4ee62f38b4a8a0dc65b314c8c8d9421b5b6815fb434fa9a6ad260d64817cd00b","job-list_v0_4_54_1227.zip":"023add753b35a5e14f1729800bc3fb85ffb42265d47f0dec12ee5d4aa4c7dc43","l1-cleanup_v0_13_9_1226.zip":"fb0d266c94ad44d9d8b7a11951e39611da2d72b4b48555aced74bd878c531c22","l1-defect_v0_1_2.zip":"21ab83b425632624b2cfc5e54f4d22d50cb5e3728dbe815017669217f5545d4b","l1-fix-workflow_v1_6_83_1226.zip":"5ffd412c873c7af81e5cfde5993538e79f0129648bb5c23c37dc7d351f6b4f1d","l1-fla_v0_3_47_1029.zip":"0bbac5f3692fc91e2c91087abd8f45ed41746162a5ec8ee38db2b7aa4ae800d2","l1-knowledge-manager_v0_5_4_0830.zip":"da4a43694d7eb52dfda56293d12da98cd647a8a6b33735ad3c940dfc77e87280","l1-study-runner_v0_2_13_0901.zip":"0cb2b93e6c9568821cf9249b348bd3c7eab9fa958482ab9120f30f283ccaa9b7","l1-workspace-viewer_v0_7_1_1218.zip":"e58edf56ca329a3ae863e38cf3174542f437d2bb1f7d30312004333048429826","L1_Workspace_HTML_071_1218.html":"9f665e2050d9bd11899dc204c5cd25ff447cdf64e75f6147adb3eec3e63cad0a","SHA256SUMS":"2b6270c78cf544aa5294b5f3eac254c3a8413da8c72e9ea32ab3bb5361d66bc6","skill-index.json":"fd1f4940d4a6d424431a1afd5b22de551895b031ea0b481cd36b4a5601ba0170","skill-updater_v0_5_45_1212.zip":"bb60d74231ee1d6beccd302c59fbf85591f91126a0a2de50716ca5ee2fa7d6cd","SKILL_UPDATER_INSTALL.md":"0b92c2dcfd4866a9947098403a90eec358b58d6d59002f413b164cd7ad9026e4","work-ledger-kernel_v0_7_51_1222.zip":"68f83a3331566fda124ee2aa70d022d9251b9114c01627ef614d52d5dc8a4e80"}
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
 prior='issue-analyzer_v0_11_58_1223.zip'
 check(skills[name]['version']=='0.11.58' and skills[name]['asset']==prior,'unexpected previous version')
 with zipfile.ZipFile(d/prior) as before,zipfile.ZipFile(z/asset) as after:
  check(before.testzip() is None,'previous archive')
  for member in ('scripts/ia_conversion.py','scripts/sdm_backend.py','scripts/site_providers.py','scripts/plus_standalone_adapter.py','scripts/adapter_config.py','scripts/ia_diff.py','.skill-main.json'):
   path='issue-analyzer/'+member
   check(before.read(path)==after.read(path),member+' changed')
  old_policy=json.loads(before.read('issue-analyzer/skillsilent/policy.json'))
  new_policy=json.loads(after.read('issue-analyzer/skillsilent/policy.json'))
  check(new_policy['actions'].pop('compare')['prefix_args']==['compare'] and old_policy==new_policy,'unexpected action drift')
 (d/prior).unlink()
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
 base=get('latest')
 check(base['tag_name']==old and not base['prerelease'],'latest changed')
 match(base,pins)
 with tempfile.TemporaryDirectory() as t:
  d=Path(t)
  run('release','download',old,'-R',repo,'-D',t)
  expected=prepare(d,z)
  check(len(expected)==23,'asset count')
  notes="Issue Analyzer 0.11.59 adds a separate compare action for issue log A and reproduction log B. Try “이슈 로그 A.sdm과 재현 로그 B.sdm 비교해줘” or “A.txt와 B.txt를 TX_REQ부터 TX_END까지 compare 해줘 증상=missing:TX_CNF”. The report lists observed event order, gaps, values, relative timing and symptom evidence. The comparison does not establish a common root cause. Existing SDM converter, provider selection and configuration files are preserved. Linux regression with synthetic captures, isolated 0.11.58 upgrade and local drift protection checked. In-house E2E, Windows, live SkillSilent and independent implementation review NOT_RUN. Existing installations with local core changes keep the no-overwrite guard. Only issue-analyzer is updated. issue-analyzer_v0_11_59_1227.zip SHA-256 f833ddec65170d4f465c593f5b14d5f4f5d82739826beb43322c2f01ff4eaf6f"
  check(get('latest')['id']==base['id'],'changed before draft')
  run('release','create',tag,'-R',repo,'--draft','--target',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'--title','L1 Skills - Issue Analyzer 0.11.59 - A and B log comparison','--notes',notes,*map(str,sorted(d.iterdir())))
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
  check(published['target_commitish']==subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'release target')
  with tempfile.TemporaryDirectory() as public:
   for n in ('skill-index.json','SHA256SUMS',asset):
    target=Path(public)/n
    subprocess.run(['curl','-fsSL','--retry','5','--retry-all-errors','--max-time','60','-o',str(target),'https://github.com/'+repo+'/releases/latest/download/'+n],check=True)
    check(sha(target)==expected[n],n+' public readback')
    if n=='skill-index.json':
     item=json.loads(target.read_bytes())['skills'][name]
     check(item==dict(version=version,revision=1,channel='stable',asset=asset,sha256=digest),'public index')
     print('INDEX_PASS',json.dumps(item,sort_keys=True),flush=True)
    if n=='SHA256SUMS':
     rows={f:h for h,f in (line.split('  ',1) for line in target.read_text().splitlines())}
     check(rows=={k:v for k,v in expected.items() if k!=n},'public checksums')
    print('PUBLIC_DOWNLOAD_PASS',n,expected[n],flush=True)
  carried={k:v for k,v in expected.items() if k in pins and k not in ('skill-index.json','SHA256SUMS','issue-analyzer_v0_11_58_1223.zip')}
  check(carried=={k:v for k,v in pins.items() if k not in ('skill-index.json','SHA256SUMS','issue-analyzer_v0_11_58_1223.zip')},'carried asset drift')
  print('CARRIED_UNCHANGED',len(carried),flush=True)
  print('RELEASE_VERIFIED',published['html_url'],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
