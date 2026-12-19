import hashlib,json,os,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath
repo='wonhwipark/L1Work'
tag='issue-analyzer-v0.11.54-e2e-20261219'
source=Path('.github/release-issue-analyzer-01151/issue-analyzer_v0_11_51_1219_development.zip')
source_sha='4217bcb6bf557de47d7ae7cc8732515ec3b17343e9d85756a9e3634d08c766d5'
asset='issue-analyzer_v0_11_54_1219.zip'
base_tag='public-skills-20261218-viewer-071'
index_sha='d8b2f6fcfd3715b2661a9589bd90d8cba07540dce7ce7169d4f9e95f05c26748'
out=Path(os.environ['RUNNER_TEMP'])/'ia54'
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
    check(source.stat().st_size==478925 and sha(source)==source_sha,'source pin')
    original=read(source);verify(original,'0.11.51')
    d=dict(original)
    allowed={'PROVIDERS.md','README.md','RELEASE_NOTES.md','SKILL.md','VALIDATION.md','VERSION','install.py','references/FULL_SKILL_GUIDE.md','references/comparison_rules.md','references/help_catalog.json','references/low_spec_routes.json','references/report_schema.md','scripts/approve_fix_plan.py','scripts/ia_pipeline.py','scripts/storage_migrate.py','skillsilent/contract.json','skillsilent/manifest.json'}
    for n in allowed:
        check(n in d and b'0.11.51' in d[n],'expected version field '+n)
        d[n]=d[n].replace(b'0.11.51',b'0.11.54').replace(b'0_11_51',b'0_11_54')
    # Preserve original dated notes; new version-specific notes explicitly identify provenance.
    for stem in ['RELEASE_NOTES','VALIDATION']:
        old=stem+'_v0_11_51.md';new=stem+'_v0_11_54.md'
        check(old in d and new not in d,'notes path')
        d[new]=d[stem+'.md']
        del d[old]
    m=json.loads(d['.skill-release.json']);m['version']='0.11.54'
    d['.skill-release.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode()
    # The prior build timestamp remains source provenance, not a claim of a new functional build.
    note=('\n\n## 0.11.54 version-only repack\nSource: 0.11.51, SHA-256 '+source_sha+'. No functional changes; prior validation is inherited, not host E2E. This candidate is not for production deployment.\n').encode()
    for n in ['RELEASE_NOTES.md','RELEASE_NOTES_v0_11_54.md','VALIDATION.md','VALIDATION_v0_11_54.md']:d[n]+=note
    d['PACKAGE_CONTENTS.sha256']=''.join(digest(b)+'  '+n+'\n' for n,b in sorted(d.items()) if n!='PACKAGE_CONTENTS.sha256').encode()
    verify(d,'0.11.54')
    for n,b in original.items():
        if n not in allowed|{'.skill-release.json','PACKAGE_CONTENTS.sha256','RELEASE_NOTES_v0_11_51.md','VALIDATION_v0_11_51.md'}:check(d[n]==b,'unexpected change '+n)
        if n.endswith('.py') and n in allowed:check(d[n]==b.replace(b'0.11.51',b'0.11.54'),'functional change '+n)
    out.mkdir()
    z=out/asset
    with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED) as f:
        for n,b in sorted(d.items()):f.writestr('issue-analyzer/'+n,b)
    check(read(z)==d,'zip readback')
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
    check(os.environ['GITHUB_REPOSITORY']==repo and os.environ['GITHUB_REF']=='refs/heads/release/issue-analyzer-01154-e2e-20261219','scope')
    z=out/asset;sums=out/'SHA256SUMS';verify(read(z),'0.11.54')
    check(sums.read_text()==sha(z)+'  '+asset+'\n','checksum')
    check(api('')['visibility']=='public','visibility')
    base=api('releases/latest');pinned=assets(base)
    check(base['tag_name']==base_tag and pinned['skill-index.json'][0]=='sha256:'+index_sha,'stable drift')
    pages=json.loads(gh('api','--paginate','--slurp','repos/'+repo+'/releases?per_page=100'))
    check(not any(r['tag_name']==tag or any(a['name']==asset for a in r['assets']) for page in pages for r in page),'duplicate')
    check(not any(r['ref']=='refs/tags/'+tag for r in api('git/matching-refs/tags/'+tag)),'tag exists')
    expected={p.name:('sha256:'+sha(p),p.stat().st_size) for p in [z,sums]}
    notes='Version-only repack of approved public v0.11.51 (source SHA-256 '+source_sha+'). No functional changes. Isolated regression runner PASS; actual in-house E2E and independent review NOT_RUN. Development candidate, not for production or automatic update. Stable Latest and index unchanged.'
    gh('release','create',tag,'-R',repo,'--draft','--latest=false','--target',os.environ['GITHUB_SHA'],'--title','Issue Analyzer v0.11.54 - E2E validation only','--notes',notes,str(z),str(sums))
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
        for a in r['assets']+[next(a for a in base['assets'] if a['name']=='skill-index.json')]:
            p=Path(t)/a['name']
            subprocess.run(['curl','-fsSL','--retry','5','--retry-all-errors','-o',str(p),a['browser_download_url']],check=True)
            check('sha256:'+sha(p)==a['digest'] and p.stat().st_size==a['size'],'public bytes')
            print('PUBLIC_DOWNLOAD_PASS',a['name'],sha(p),p.stat().st_size,flush=True)
    latest=api('releases/latest');check(latest['id']==base['id'] and assets(latest)==pinned,'stable drift')
    print('RELEASE_VERIFIED',r['html_url'],'draft=false prerelease=false make_latest=false',flush=True)
if __name__=='__main__':
    {'build':build,'publish':publish}[sys.argv[1]]()
