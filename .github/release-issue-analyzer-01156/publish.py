import hashlib,json,os,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath
repo='wonhwipark/L1Work'
tag='issue-analyzer-v0.11.56-e2e-20261222'
source=Path('.github/release-issue-analyzer-01156/issue-analyzer_v0_11_56_1222.zip')
source_sha='95fa6ebce6dbb1d4ed5adc8caa1499e3179d4d96511e4cb424fe78f693aefb5e'
asset='issue-analyzer_v0_11_56_1222.zip'
base_tag='public-skills-20261222-workflow-1681-kernel-0751'
index_sha='499948dc8c6c2197cd227837aee9e4d93ebd2b82e73dff69c1f60d5f9f63e9a2'
out=Path(os.environ['RUNNER_TEMP'])/'ia56'
def check(ok,msg):
    if not ok: raise RuntimeError(msg)
def digest(b): return hashlib.sha256(b).hexdigest()
def sha(p): return digest(p.read_bytes())
def read(p):
    with zipfile.ZipFile(p) as z:
        check(z.testzip() is None,'CRC')
        names=z.namelist()
        check(len(names)==len(set(n.lower() for n in names)),'duplicate')
        for i in z.infolist():
            check(i.filename.startswith('issue-analyzer/') and '..' not in PurePosixPath(i.filename).parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and not i.is_dir(),'unsafe path')
        return {n.removeprefix('issue-analyzer/'):z.read(n) for n in names}
def verify(d,version):
    m=json.loads(d['.skill-release.json'])
    check(m['version']==version and m['channel']=='development_not_for_deployment','manifest version/channel')
    check(d['VERSION'].strip().decode()==version,'VERSION')
    rows=dict((n,h) for h,n in (line.split('  ',1) for line in d['PACKAGE_CONTENTS.sha256'].decode().splitlines()))
    check(rows=={n:digest(b) for n,b in d.items() if n!='PACKAGE_CONTENTS.sha256'},'manifest mismatch')
def build():
    check(source.stat().st_size==498316 and sha(source)==source_sha,'pinned ZIP')
    d=read(source)
    verify(d,'0.11.56')
    check(len(d)==163 and 'scripts/adapter_config.py' in d and 'scripts/adapter_intent.py' in d and 'tests/test_adapter_config_v01156.py' in d,'payload')
    check(all(json.loads(d['skillsilent/'+key+'.json'])['skill_version']=='0.11.56' for key in ['manifest','contract']),'version')
    out.mkdir()
    z=out/asset
    z.write_bytes(source.read_bytes())
    check(sha(z)==source_sha,'copy')
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)/'issue-analyzer'
        with zipfile.ZipFile(z) as f:f.extractall(t)
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
        env.pop('GH_TOKEN',None);env.pop('GITHUB_TOKEN',None)
        subprocess.run([sys.executable,'-B','tests/run_tests.py'],cwd=root,env=env,check=True)
    (out/'SHA256SUMS').write_text(sha(z)+'  '+asset+'\n',encoding='ascii')
    print('BUILD_AND_REGRESSION_PASS',asset,sha(z),z.stat().st_size,flush=True)
def gh(*a):return subprocess.check_output(['gh',*a],text=True).strip()
def api(p):return json.loads(gh('api','repos/'+repo+('/'+p if p else '')))
def assets(r):return {a['name']:(a['digest'],a['size'],a['id']) for a in r['assets']}
def publish():
    check(os.environ['GITHUB_REPOSITORY']==repo and os.environ['GITHUB_REF']=='refs/heads/release/issue-analyzer-01156-e2e-20261222','scope')
    z=out/asset;sums=out/'SHA256SUMS';verify(read(z),'0.11.56')
    check(sha(z)==source_sha,'publish pin')
    check(sums.read_text()==sha(z)+'  '+asset+'\n','checksum')
    check(api('')['visibility']=='public','visibility')
    base=api('releases/latest');pinned=assets(base)
    check(base['tag_name']==base_tag and pinned['skill-index.json'][0]=='sha256:'+index_sha,'stable drift')
    pages=json.loads(gh('api','--paginate','--slurp','repos/'+repo+'/releases?per_page=100'))
    check(not any(r['tag_name']==tag or any(a['name']==asset for a in r['assets']) for page in pages for r in page),'duplicate')
    check(not any(r['ref']=='refs/tags/'+tag for r in api('git/matching-refs/tags/'+tag)),'tag exists')
    expected={p.name:('sha256:'+sha(p),p.stat().st_size) for p in [z,sums]}
    notes='Natural-language adapter management for E2E validation. Based on v0.11.55. Supports listing, probing and selecting approved local adapters, with atomic configuration updates and rollback. Enabling knowledge links requires an authorized site policy and a successful probe. Offline regression passed (58 test modules including 17 new adapter checks). Actual in-house E2E, Windows and independent implementation review NOT_RUN. Not for production or automatic updates. Stable Latest and index unchanged. SHA-256 '+source_sha
    gh('release','create',tag,'-R',repo,'--draft','--latest=false','--target',os.environ['GITHUB_SHA'],'--title','Issue Analyzer v0.11.56 - E2E validation only','--notes',notes,str(z),str(sums))
    draft=next(r for r in api('releases?per_page=100') if r['tag_name']==tag)
    def match(r):check({a['name']:(a['digest'],a['size']) for a in r['assets']}==expected,'asset metadata')
    check(draft['draft'] and not draft['prerelease'],'draft state');match(draft)
    with tempfile.TemporaryDirectory() as t:
        gh('release','download',tag,'-R',repo,'-D',t)
        check({p.name:('sha256:'+sha(p),p.stat().st_size) for p in Path(t).iterdir()}==expected,'draft bytes')
    check(api('releases/latest')['id']==base['id'],'stable before publish')
    gh('api','-X','PATCH','repos/'+repo+'/releases/'+str(draft['id']),'-F','draft=false','-F','prerelease=false','-f','make_latest=false')
    r=api('releases/tags/'+tag);check(not r['draft'] and not r['prerelease'],'public state');match(r)
    with tempfile.TemporaryDirectory() as t:
        for a in r['assets']+[next(a for a in base['assets'] if a['name']=='skill-index.json'),next(a for a in base['assets'] if a['name']=='SHA256SUMS')]:
            p=Path(t)/a['name']
            subprocess.run(['curl','-fsSL','--retry','5','--retry-all-errors','-o',str(p),a['browser_download_url']],check=True)
            check('sha256:'+sha(p)==a['digest'] and p.stat().st_size==a['size'],'public bytes')
            print('PUBLIC_DOWNLOAD_PASS',a['name'],sha(p),p.stat().st_size,flush=True)
    latest=api('releases/latest');check(latest['id']==base['id'] and assets(latest)==pinned,'stable drift')
    print('RELEASE_VERIFIED',r['html_url'],'draft=false prerelease=false make_latest=false',flush=True)
if __name__=='__main__':
    {'build':build,'publish':publish}[sys.argv[1]]()
