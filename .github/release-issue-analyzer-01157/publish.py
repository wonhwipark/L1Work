import hashlib,json,os,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath
repo='wonhwipark/L1Work'
tag='issue-analyzer-v0.11.57-e2e-20261223'
source=Path('.github/release-issue-analyzer-01157/issue-analyzer_v0_11_57_1223.zip')
source_sha='9b32f1a08e70f2f0ed39bbbb8b1e3d7fcc40af3f1c3e7150fe692ec51bc2a6f3'
asset='issue-analyzer_v0_11_57_1223.zip'
base_tag='public-skills-20261222-workflow-1681-kernel-0751'
index_sha='499948dc8c6c2197cd227837aee9e4d93ebd2b82e73dff69c1f60d5f9f63e9a2'
out=Path(os.environ['RUNNER_TEMP'])/'ia57'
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
    check(source.stat().st_size==504872 and sha(source)==source_sha,'pinned ZIP')
    d=read(source)
    verify(d,'0.11.57')
    check(len(d)==164 and 'scripts/ia_knowledge_links.py' in d and 'tests/test_knowledge_links_v01157.py' in d and 'tests/test_knowledge_links_v01155.py' in d,'payload')
    check(all(json.loads(d['skillsilent/'+key+'.json'])['skill_version']=='0.11.57' for key in ['manifest','contract']),'version')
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
    check(os.environ['GITHUB_REPOSITORY']==repo and os.environ['GITHUB_REF']=='refs/heads/release/issue-analyzer-01157-e2e-20261223','scope')
    z=out/asset;sums=out/'SHA256SUMS';verify(read(z),'0.11.57')
    check(sha(z)==source_sha,'publish pin')
    check(sums.read_text()==sha(z)+'  '+asset+'\n','checksum')
    check(api('')['visibility']=='public','visibility')
    base=api('releases/latest');pinned=assets(base)
    check(base['tag_name']==base_tag and pinned['skill-index.json'][0]=='sha256:'+index_sha,'stable drift')
    pages=json.loads(gh('api','--paginate','--slurp','repos/'+repo+'/releases?per_page=100'))
    check(not any(r['tag_name']==tag or any(a['name']==asset for a in r['assets']) for page in pages for r in page),'duplicate')
    check(not any(r['ref']=='refs/tags/'+tag for r in api('git/matching-refs/tags/'+tag)),'tag exists')
    expected={p.name:('sha256:'+sha(p),p.stat().st_size) for p in [z,sums]}
    notes='Externally authored review-derived candidate for E2E validation. Based on v0.11.56. Changes only the knowledge-link follow-up in scripts/ia_knowledge_links.py: a bounded ASCII reason code in knowledge_link.status so an absent follow-up is diagnosable, acceptance of MIXED_BOUNDARY when every matched ownership item is L1/OWNED, and the accepted follow-up persisted as knowledge_followup.json. The approved-capture pin, the default-off policy, the one-hop limit, HYPOTHESIS_ONLY output, and the final report and its digest are unchanged. Offline regression passed: 48 of 59 test modules on Windows Python 3.11, including 11 new checks; the 11 failing modules fail identically on the unmodified v0.11.56 for environment reasons. Linux Python 3.12 is the reference environment, so this run is the authoritative regression. In-house merge decision, in-house E2E, Windows field use and independent implementation review NOT_RUN. Not for production or automatic updates. Stable Latest and index unchanged. SHA-256 '+source_sha
    gh('release','create',tag,'-R',repo,'--draft','--latest=false','--target',os.environ['GITHUB_SHA'],'--title','Issue Analyzer v0.11.57 - E2E validation only','--notes',notes,str(z),str(sums))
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
