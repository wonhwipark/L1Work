"""Package facts, before the browser checks in review/. The old main page must stay the published one."""
import hashlib,json,re,zipfile
from pathlib import Path
here=Path(__file__).parent
u={x['skill']:x for x in json.loads((here/'request.json').read_bytes())['updates']}
v,j=(zipfile.ZipFile(here/u[n]['zip']) for n in ('l1-workspace-viewer','job-list'))
read=lambda z,end:z.read(next(n for n in z.namelist() if n.endswith(end)))
main=next(n for n in v.namelist() if n.endswith('/dist/index.html') and '/work/' not in n)
assert hashlib.sha256(v.read(main)).hexdigest()=='1c8324e284821f7116752b267f892b9de8a8656f42899bc3d4966e329179830a','main HTML differs from 0.7.1'
work=read(v,'/dist/work/index.html')
assert b'mockRead' not in work and b'Viewer 0.8.1' in work
inside=lambda n:j.read('job-list/payload/viewer_081/'+n)
assert inside(u['l1-workspace-viewer']['zip'])==(here/u['l1-workspace-viewer']['zip']).read_bytes(),'the job installs another Viewer'
assert inside('viewer_run_link.py')==(here/'review/viewer_run_link.py').read_bytes()
(here/'review/new-work-menu.js').write_bytes(inside('new-work-menu.js'))
print('PASS package facts')
