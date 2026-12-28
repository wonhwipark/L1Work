"""Every supported Workflow/Kernel pair as published, with the published and the new Viewer. Synthetic data only.
argv: file for the attempt responses used by attempt_browser.js"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import publish_release as pr

PIN = {
    "l1-fix-workflow_v1_6_78_1215.zip": "b68f912f17f0f87735de341f4400720c598c0954803bc8ecd7379f58f492eae6",
    "work-ledger-kernel_v0_7_49_1215.zip": "54209c227a169785153cc92122741dc7321f40d4b490ec384794f37b9011f37c",
    "l1-fix-workflow_v1_6_83_1226.zip": "5ffd412c873c7af81e5cfde5993538e79f0129648bb5c23c37dc7d351f6b4f1d",
    "work-ledger-kernel_v0_7_51_1222.zip": "68f83a3331566fda124ee2aa70d022d9251b9114c01627ef614d52d5dc8a4e80",
    "l1-fix-workflow_v1_6_84_1229.zip": "2884002f640e2528d2dd7e3c85e52bcfaa94b011760e70ae04c74178dfbb3bce",
    "work-ledger-kernel_v0_7_52_1229.zip": "c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a"
}
PAIRS = [("1.6.78", "0.7.49", "public-skills-20261218-viewer-071", "l1-fix-workflow_v1_6_78_1215.zip", "work-ledger-kernel_v0_7_49_1215.zip"),
         ("1.6.83", "0.7.51", "public-skills-20261229-viewer-073", "l1-fix-workflow_v1_6_83_1226.zip", "work-ledger-kernel_v0_7_51_1222.zip"),
         ("1.6.84", "0.7.52", "public-skills-20261229-workflow-1684", "l1-fix-workflow_v1_6_84_1229.zip", "work-ledger-kernel_v0_7_52_1229.zip")]
folder, req = pr.load_request(HERE.parent)
U = {x['skill']: x for x in req['updates']}; u = U['l1-workspace-viewer']; wf = U['l1-fix-workflow']
# The new Workflow comes from this request; the Kernel is the published one.
NEW = (wf['version'], '0.7.52')
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1'); env.pop('GH_TOKEN', None)

def run(*argv, **kw):
    return subprocess.run([sys.executable, *map(str, argv)], env=dict(env, **kw), capture_output=True, text=True, timeout=120)

with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    rel, pins, index = pr.baseline(t, req)
    for skill, at in (('l1-fix-workflow', 0), ('work-ledger-kernel', 1)):  # the Latest pair must be the newest supported pair
        assert index['skills'][skill]['version'] == PAIRS[-1][at], skill
    asset = index['skills'][u['skill']]['asset']
    old = pr.safe_extract(pr.fetch_asset(rel['tag_name'], pins, asset, t), t / 'old') / 'releases' / u['from'] / 'integration'
    new = pr.safe_extract(folder / u['zip'], t / 'new') / 'releases' / u['version'] / 'integration'
    sys.path.insert(0, str(new)); sys.dont_write_bytecode = True
    import preflight
    versions = [p[:2] for p in PAIRS] + [NEW]
    assert preflight.SUPPORTED == tuple(versions)
    roots = [[pr.safe_extract(pr.fetch_asset(p[2], PIN, name, t), t / name[:-4]) for name in p[3:]] for p in PAIRS]
    roots.append([pr.safe_extract(folder / wf['zip'], t / 'new-workflow'), roots[-1][1]])
    last = None
    for n, (w, k) in enumerate(roots):
        def probe(viewer):
            r = run(HERE / 'compat_probe.py', w, k, viewer); assert r.returncode == 0, r.stderr[-800:]
            return json.loads(re.sub(r'"(updated_at|revision)": "[^"]*"', '"x": "x"', r.stdout))
        b = probe(new)
        assert b['preflight'] == 'PASS' and b['ledger_unchanged'] and b['versions'] == list(versions[n]), b
        if n < len(PAIRS):  # published pairs: same answers as the published Viewer
            a = probe(old); assert a == b, (a, b)
        else:  # new Workflow: closed in the published Viewer, same answers as the previous pair in the new one
            r = run(old / 'preflight.py', PYTHONPATH=os.pathsep.join(map(str, (old, w, k)))); assert r.returncode == 1
            assert {**last, 'versions': 0} == {**b, 'versions': 0}, (last, b)
        last = b
        r = run(HERE / 'attempt_check.py', new, w, k, sys.argv[1]); assert r.returncode == 0, r.stderr[-1500:]
        print('PASS', *versions[n], r.stdout.strip())
        for m, (_, other) in enumerate(roots[:len(PAIRS)]):
            r = run(new / 'preflight.py', PYTHONPATH=os.pathsep.join(map(str, (new, w, other))))
            assert (r.returncode == 0) == ((versions[n][0], versions[m][1]) in versions), 'mixed pair must stay closed'
print('PASS mixed pairs closed')
