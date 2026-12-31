"""Package facts, before the browser checks in review/. The old main page must stay the published one."""
import hashlib,json,re,zipfile
from pathlib import Path
here=Path(__file__).parent
u={x['skill']:x for x in json.loads((here/'request.json').read_bytes())['updates']}
v=zipfile.ZipFile(here/u['l1-workspace-viewer']['zip'])
read=lambda z,end:z.read(next(n for n in z.namelist() if n.endswith(end)))
main=next(n for n in v.namelist() if n.endswith('/dist/index.html') and '/work/' not in n)
assert hashlib.sha256(v.read(main)).hexdigest()=='1c8324e284821f7116752b267f892b9de8a8656f42899bc3d4966e329179830a','main HTML differs from 0.7.1'
work=read(v,'/dist/work/index.html')
assert b'mockRead' not in work and b'Viewer 0.8.3' in work
contract=json.loads(read(v,'/integration/contract.json'))
assert contract['viewer']=='0.8.3' and contract['link_contract']==1
assert b'LINK_CONTRACT = 1\n' in (here/'review/viewer_run_link.py').read_bytes()
assert not any(n.split('/',1)[0]!='l1-workspace-viewer_v0_8_3_1231' for n in v.namelist()),'folder name'
print('PASS package facts')
