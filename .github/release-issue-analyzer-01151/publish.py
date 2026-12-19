"""Approved exact-byte E2E release; no stable-index or production changes."""
import hashlib, json, os, stat, subprocess, tempfile, zipfile
from pathlib import Path, PurePosixPath
repo = 'wonhwipark/L1Work'
tag = 'issue-analyzer-v0.11.51-e2e-20261219'
old = 'public-skills-20261218-viewer-071'
index_digest = 'd8b2f6fcfd3715b2661a9589bd90d8cba07540dce7ce7169d4f9e95f05c26748'
asset = 'issue-analyzer_v0_11_51_1219_development.zip'
digest = '4217bcb6bf557de47d7ae7cc8732515ec3b17343e9d85756a9e3634d08c766d5'
def run(*a):
    return subprocess.check_output(['gh', *a], text=True).strip()
def api(path):
    return json.loads(run('api', 'repos/'+repo+('/' + path if path else '')))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok, message):
    if not ok: raise RuntimeError(message)
def assets(r):
    return {a['name']:(a['id'],a['digest'],a['size']) for a in r['assets']}
def download(url, target):
    subprocess.run(['curl','-fsSL','--retry','5','--retry-all-errors','--max-time','120','-o',str(target),url],check=True)
def validate(z):
    check(z.name==asset and z.stat().st_size==478925 and sha(z)==digest,'input mismatch')
    with zipfile.ZipFile(z) as f:
        names=f.namelist()
        check(f.testzip() is None and len(names)==len(set(n.lower() for n in names)), 'CRC/duplicate')
        for i in f.infolist():
            p=PurePosixPath(i.filename)
            check(i.filename.startswith('issue-analyzer/') and '..' not in p.parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16), 'unsafe path')
        prefix='issue-analyzer/'
        m=json.loads(f.read(prefix+'.skill-release.json'))
        check(m['version']=='0.11.51' and m['channel']=='development_not_for_deployment','manifest')
        rows=f.read(prefix+'PACKAGE_CONTENTS.sha256').decode().splitlines()
        check(len(rows)+1==len(names),'manifest length')
        for line in rows:
            h,n=line.split('  ',1)
            check(hashlib.sha256(f.read(prefix+n)).hexdigest()==h,'manifest '+n)
        for n in ['VERSION','install.py','SKILL.md','skillsilent/manifest.json','skillsilent/contract.json']:
            check(prefix+n in names,'missing '+n)
def main():
    check(os.environ['GITHUB_REPOSITORY']==repo and os.environ['GITHUB_REF']=='refs/heads/release/issue-analyzer-01151-e2e-20261219','wrong scope')
    z=Path(__file__).parent/asset
    validate(z)
    check(api('')['visibility']=='public','visibility')
    base=api('releases/latest')
    check(base['tag_name']==old and not base['draft'] and not base['prerelease'],'stable Latest drift')
    pinned=assets(base)
    check(pinned['skill-index.json'][1]=='sha256:'+index_digest,'stable index drift')
    all_releases=json.loads(run('api','--paginate','--slurp','repos/'+repo+'/releases?per_page=100'))
    check(not any(r['tag_name']==tag or any(a['name']==asset for a in r['assets']) for page in all_releases for r in page),'existing release or asset; stop')
    refs=json.loads(run('api','repos/'+repo+'/git/matching-refs/tags/'+tag))
    check(not any(r['ref']=='refs/tags/'+tag for r in refs),'existing tag')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        sums=d/'SHA256SUMS'
        sums.write_text(digest+'  '+asset+'\n',encoding='ascii')
        expected={asset:(digest,478925),sums.name:(sha(sums),sums.stat().st_size)}
        notes='사내 E2E 검증 전용 개발 후보 (development_not_for_deployment). 운영 설치/자동 업데이트/Latest 승격 금지. v0.11.50 기준 r0002, provider interface/mock/contract tests, adapter 및 사용자 설정·History 보존. 격리 Linux 자체시험 56개 파일 PASS; 실제 사내 SDM parser/adapter, FLA/Workflow/Kernel/Viewer, Workspace, 업무 GPT E2E 및 독립 리뷰 NOT_RUN. 기존 안정판·skill-index.json 미변경. 승인된 원본 ZIP 478925 bytes SHA-256 '+digest
        print('PRECHECK_PASS stable='+old+' input='+digest,flush=True)
        run('release','create',tag,'-R',repo,'--draft','--latest=false','--target',os.environ['GITHUB_SHA'],'--title','Issue Analyzer v0.11.51 · E2E validation only','--notes',notes,str(z),str(sums))
        draft=next(r for r in json.loads(run('api','repos/'+repo+'/releases?per_page=100')) if r['tag_name']==tag)
        check(draft['draft'] and not draft['prerelease'],'draft state')
        def match(r):
            check({a['name']:(a['digest'],a['size']) for a in r['assets']}=={n:('sha256:'+h,s) for n,(h,s) in expected.items()},'asset metadata mismatch')
        match(draft)
        draft_dir=d/'draft'; draft_dir.mkdir()
        run('release','download',tag,'-R',repo,'-D',str(draft_dir))
        check({p.name:(sha(p),p.stat().st_size) for p in draft_dir.iterdir()}==expected,'draft readback')
        check(api('releases/latest')['id']==base['id'],'Latest drift before publishing')
        run('api','-X','PATCH','repos/'+repo+'/releases/'+str(draft['id']),'-F','draft=false','-F','prerelease=false','-f','make_latest=false')
        published=api('releases/tags/'+tag)
        check(not published['draft'] and not published['prerelease'],'published state')
        match(published)
        for a in published['assets']:
            p=d/('remote-'+a['name'])
            download(a['browser_download_url'],p)
            check((sha(p),p.stat().st_size)==expected[a['name']],'public readback '+a['name'])
            print('PUBLIC_DOWNLOAD_PASS',a['name'],sha(p),p.stat().st_size,flush=True)
        stable=api('releases/latest')
        check(stable['id']==base['id'] and assets(stable)==pinned,'stable release drift')
        p=d/'stable-index.json'
        download(next(a['browser_download_url'] for a in stable['assets'] if a['name']=='skill-index.json'),p)
        check(sha(p)==index_digest,'public stable index drift')
        print('STABLE_LATEST_UNCHANGED',stable['tag_name'], 'INDEX_SHA256',sha(p),flush=True)
        print('RELEASE_VERIFIED',published['html_url'],'draft=false prerelease=false make_latest=false',flush=True)
if __name__=='__main__': main()
