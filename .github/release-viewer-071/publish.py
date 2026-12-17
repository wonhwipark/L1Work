"""Run only after approval of the exact staging package. Requires gh with L1Work release access."""
import hashlib,json,subprocess,tempfile,zipfile,shutil,sys
from pathlib import Path
repo='wonhwipark/L1Work'
old='public-skills-20261218-viewer-070'
tag='public-skills-20261218-viewer-071'
name='l1-workspace-viewer'
asset='l1-workspace-viewer_v0_7_1_1218.zip'
html='L1_Workspace_HTML_071_1218.html'
htmlsha='9f665e2050d9bd11899dc204c5cd25ff447cdf64e75f6147adb3eec3e63cad0a'
digest='e58edf56ca329a3ae863e38cf3174542f437d2bb1f7d30312004333048429826'
pins={
  "autotask-builder_v0_4_24_0918.zip": "0f2765d6d779dedb42dc5fb1d2c379d3f5587f3b056646a4bd40ab1d547be698",
  "cl-ait-dev-orchestrator_v0_1_11_0919.zip": "a8db8a7878cde2e69d386b76e7f183cc7345ead6d1229c114e02c3aa9fc9554d",
  "code-analyzer_v0_15_4_1119.zip": "11e1da15ee12e750c3652190c348a7fc8e31aa1741876e3c06bc0af3413b16af",
  "code-fix_v0_4_19_20260928.zip": "f170df1e3a538249c9ceb14249d37f00c6a486da81e40f7ac29b84a4ba3e2944",
  "doc-converter_v0_2_26_1117.zip": "b0ebd0aa4d771adc30648ab2bce23a3c1648e408984bedb36d0e3da45108312c",
  "hld-code-compare_v0_10_15_0825.zip": "c02296c33b8eadf77b2febe826f542a6c42572e3fc2b40b6fd621ea6deb501e3",
  "hld-code-implement_v0_5_14_0815.zip": "26cd3dae17f2359a4e202d9be69d00bbf32fd8f994506cfa2ff248c2a875abf9",
  "hld-composer_v0_4_32_1008.zip": "baf21608d99453696959bacd864991ec010a6c2a276cb2c3f96f9a375f31ead0",
  "job-list_v0_4_39_1128.zip": "9d4fd7c31555080df50ce0b7fda728f81f37ad9ca26baf1fd52faf5c0ce03d84",
  "l1-cleanup_v0_13_8_1212.zip": "417a5f8072b53f4107c1faf2c665a7d9b8eb339853c07fd33c4df7255107d36c",
  "l1-defect_v0_1_2.zip": "21ab83b425632624b2cfc5e54f4d22d50cb5e3728dbe815017669217f5545d4b",
  "l1-fix-workflow_v1_6_78_1215.zip": "b68f912f17f0f87735de341f4400720c598c0954803bc8ecd7379f58f492eae6",
  "l1-fla_v0_3_47_1029.zip": "0bbac5f3692fc91e2c91087abd8f45ed41746162a5ec8ee38db2b7aa4ae800d2",
  "l1-knowledge-manager_v0_5_4_0830.zip": "da4a43694d7eb52dfda56293d12da98cd647a8a6b33735ad3c940dfc77e87280",
  "l1-study-runner_v0_2_13_0901.zip": "0cb2b93e6c9568821cf9249b348bd3c7eab9fa958482ab9120f30f283ccaa9b7",
  "l1-workspace-viewer_v0_7_0_1218.zip": "68054c18155d4d609313738ba50b00131347d33eeb132e1f783d38ddc437fcc1",
  "L1_Workspace_HTML_070_1218.html": "3fa57bd95e7c010ddffce29f488b61c097919bd4254b825a452a6c6ef47ca7ca",
  "SHA256SUMS": "71ccd39f9e869e2c22025ce15a2ab53af72d2282b57376696e966108f07e48fc",
  "skill-index.json": "d70ad1a22271724c8258cf927e13231fd1948e2cfc16e9bc39a0b541864dac7a",
  "skill-updater_v0_5_45_1212.zip": "bb60d74231ee1d6beccd302c59fbf85591f91126a0a2de50716ca5ee2fa7d6cd",
  "SKILL_UPDATER_INSTALL.md": "0b92c2dcfd4866a9947098403a90eec358b58d6d59002f413b164cd7ad9026e4",
  "work-ledger-kernel_v0_7_49_1215.zip": "54209c227a169785153cc92122741dc7321f40d4b490ec384794f37b9011f37c"
}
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
 check(sha(z)==digest and z.name==asset,'viewer digest')
 for n,h in pins.items():check(sha(d/n)==h,n)
 p=d/'skill-index.json'
 idx=json.loads(p.read_bytes())
 skills=idx['skills']
 check(idx['schema_version']==1 and len(skills)==18 and skills[name]['version']=='0.7.0','unexpected index')
 check({i['asset'] for i in skills.values()}=={n for n in pins if n.endswith('.zip')},'index set')
 for i in skills.values():check(i['sha256'].lower()==pins[i['asset']],'index digest')
 check(sha(z.with_name(html))==htmlsha,'html digest')
 (d/skills[name]['asset']).unlink()
 (d/'L1_Workspace_HTML_070_1218.html').unlink()
 shutil.copyfile(z.with_name(html),d/html)
 shutil.copyfile(z,d/asset)
 for f in d.glob('*.zip'):
  with zipfile.ZipFile(f) as q:check(q.testzip() is None,f.name)
 skills[name]=dict(version='0.7.1',revision=1,channel='stable',asset=asset,sha256=digest)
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
  check(len(expected)==22,'asset count')
  notes='Viewer 0.7.1 · 인증 화면 자동 갱신 및 Linux Sync Agent(기본 비활성). 별도 HTML은 오프라인 예시. 기존 17종 유지. 격리 설치·합성 API/복구·브라우저 자체시험. 사내 어댑터·설치·운영·독립 리뷰 NOT_RUN.\n'+asset+' SHA-256 '+digest+'\n'+html+' SHA-256 '+htmlsha
  check(run('api','repos/wonhwipark/CoWork-Skill-Collab/branches/main','--jq','.commit.sha')==z.with_name('head').read_text().strip(),'CoWork main moved')
  run('release','create',tag,'-R',repo,'--draft','--target',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'--title','L1 Skills · Viewer 0.7.1 · Dashboard + Linux Sync','--notes',notes,*map(str,sorted(d.iterdir())))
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
   for n in ('skill-index.json','SHA256SUMS',asset,html):
    target=Path(public)/n
    subprocess.run(['curl','-fsSL','--retry','5','--retry-all-errors','--max-time','30','-o',str(target),'https://github.com/'+repo+'/releases/latest/download/'+n],check=True)
    check(sha(target)==expected[n],n+' public readback')
  print(json.dumps(expected))
  print(published['html_url'])
if __name__=='__main__':main(Path(sys.argv[1]).resolve())


