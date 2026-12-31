"""Every supported Workflow/Kernel pair as published, with the published and the new Viewer. Synthetic data only.
argv: files for the responses used by attempt_browser.js and overview_browser.js"""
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
    "l1-fix-workflow_v1_6_85_1229.zip": "e9c5b27a54e858c2f38ecadba06c1ffbd77cc07420bfaf9cc14c8e2ca73719b8",
    "work-ledger-kernel_v0_7_52_1229.zip": "c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a",
    "l1-fix-workflow_v1_6_86_1229.zip": "93aa50f04897e76bb395e21c5507299ec08c00cd6723289213a0fe24f15214d4",
    "work-ledger-kernel_v0_7_53_1229.zip": "aee63a124ff6b1ed96b8d3323510bed7c60c2245ba467852a1d39305b32d0849"
}
PAIRS = [("1.6.78", "0.7.49", "public-skills-20261218-viewer-071", "l1-fix-workflow_v1_6_78_1215.zip", "work-ledger-kernel_v0_7_49_1215.zip"),
         ("1.6.83", "0.7.51", "public-skills-20261229-viewer-073", "l1-fix-workflow_v1_6_83_1226.zip", "work-ledger-kernel_v0_7_51_1222.zip"),
         ("1.6.84", "0.7.52", "public-skills-20261229-workflow-1684", "l1-fix-workflow_v1_6_84_1229.zip", "work-ledger-kernel_v0_7_52_1229.zip"),
         ("1.6.85", "0.7.52", "public-skills-20261229-evidence-check-workflow-1685", "l1-fix-workflow_v1_6_85_1229.zip", "work-ledger-kernel_v0_7_52_1229.zip"),
         ("1.6.86", "0.7.53", "public-skills-20261230-record-quality-078", "l1-fix-workflow_v1_6_86_1229.zip", "work-ledger-kernel_v0_7_53_1229.zip")]
folder, req = pr.load_request(HERE.parent)
u = next(x for x in req['updates'] if x['skill'] == 'l1-workspace-viewer')
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1'); env.pop('GH_TOKEN', None)

def run(*argv, **kw):
    return subprocess.run([sys.executable, *map(str, argv)], env=dict(env, **kw), capture_output=True, text=True, timeout=120)

with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    rel, pins, index = pr.baseline(t, req)
    for skill, at in (('l1-fix-workflow', 0), ('work-ledger-kernel', 1)):  # the Latest pair must be the newest published pair
        assert index['skills'][skill]['version'] == PAIRS[-1][at], skill
    asset = index['skills'][u['skill']]['asset']
    old = pr.safe_extract(pr.fetch_asset(rel['tag_name'], pins, asset, t), t / 'old') / 'releases' / u['from'] / 'integration'
    new = pr.safe_extract(folder / u['zip'], t / 'new') / 'releases' / u['version'] / 'integration'
    sys.path.insert(0, str(new)); sys.dont_write_bytecode = True
    import preflight
    assert preflight.SUPPORTED == tuple(p[:2] for p in PAIRS)
    roots = [[pr.safe_extract(pr.fetch_asset(p[2], PIN, name, t) if p[2] else folder / name, t / name[:-4]) for name in p[3:]] for p in PAIRS]
    for n, (w, k) in enumerate(roots):
        def probe(viewer):
            r = run(HERE / 'compat_probe.py', w, k, viewer); assert r.returncode == 0, r.stderr[-800:]
            # "viewer" is new in 0.8.2: the page compares it with its own version. Nothing else may differ.
            return json.loads(re.sub(r'"viewer": "[^"]*", |, "viewer": "[^"]*"', '', re.sub(r'"(updated_at|revision)": "[^"]*"', '"x": "x"', r.stdout)))
        b = probe(new)
        a = probe(old)
        assert a == b and b['preflight'] == 'PASS' and b['ledger_unchanged'] and b['versions'] == list(PAIRS[n][:2]), (a, b)
        r = run(HERE / 'attempt_check.py', new, w, k, sys.argv[1]); assert r.returncode == 0, r.stderr[-1500:]
        print('PASS', *PAIRS[n][:2], r.stdout.strip())
        for m, (_, other) in enumerate(roots):
            r = run(new / 'preflight.py', PYTHONPATH=os.pathsep.join(map(str, (new, w, other))))
            assert (r.returncode == 0) == ((PAIRS[n][0], PAIRS[m][1]) in preflight.SUPPORTED), 'mixed pair must stay closed'
    # Overview, through the reference connector, on the published pair and on the new pair
    for pair in roots[-2:]:
        r = run(HERE / 'overview_check.py', new.parent, *pair, HERE, sys.argv[2]); assert r.returncode == 0, r.stderr[-1500:]
        print(r.stdout.strip())
print('PASS mixed pairs closed')
