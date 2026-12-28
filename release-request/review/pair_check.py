"""Compare the Viewer read path of the published and the new Workflow/Kernel pair on synthetic data."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish_release as pr

folder, req = pr.load_request(Path(__file__).resolve().parents[1])
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    rel, pins, index = pr.baseline(t, req)
    new, old = {}, {}
    for u in req['updates']:
        n = u['skill']
        new[n] = pr.safe_extract(folder / u['zip'], t / 'new' / n)
        old[n] = pr.safe_extract(pr.fetch_asset(rel['tag_name'], pins, index['skills'][n]['asset'], t), t / 'old' / n)
    integ = lambda s, v: str(s['l1-workspace-viewer'] / 'releases' / v / 'integration')
    ver = {u['skill']: u for u in req['updates']}['l1-workspace-viewer']
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1'); env.pop('GH_TOKEN', None)
    def probe(w, k, i):
        out = subprocess.run([sys.executable, str(Path(__file__).with_name('compat_probe.py')), str(w['l1-fix-workflow']),
                              str(k['work-ledger-kernel']), i], env=env, capture_output=True, text=True, timeout=120, check=True).stdout
        d = json.loads(re.sub(r'"(updated_at|revision)": "[^"]*"', '"x": "x"', out)); d.pop('versions')
        return d
    base = probe(old, old, integ(old, ver['from']))
    assert base['preflight'] == 'PASS' and base['ledger_unchanged']
    for w in (new, old):
        assert probe(w, w, integ(new, ver['version'])) == base, 'read path differs'
    for w, k in ((new, old), (old, new)):
        e = dict(env, PYTHONPATH=os.pathsep.join([integ(new, ver['version']), str(w['l1-fix-workflow']), str(k['work-ledger-kernel'])]))
        r = subprocess.run([sys.executable, integ(new, ver['version']) + '/preflight.py'], env=e, capture_output=True)
        assert r.returncode == 1, 'mixed pair must stay closed'
print('PASS Viewer read path equal for old and new pair; mixed pairs closed')
