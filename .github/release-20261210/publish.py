import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

REPO = 'wonhwipark/L1Work'
TAG = 'public-skills-20261210'
PIN = '7f9aa961bde101468596f944ff9e120d768c8aca'
stage = Path(__file__).resolve().parent
source = stage.parents[1]
temp = Path(os.environ['RUNNER_TEMP'])
assets = temp / 'l1work-skill-release'
assets.mkdir()
assert os.environ['GITHUB_REPOSITORY'] == REPO
assert subprocess.check_output(['git', 'rev-parse', 'HEAD^'], cwd=source, text=True).strip() == PIN

manifest = json.loads((stage / 'skill-index.json').read_text())
assert manifest['schema_version'] == 1 and len(manifest['skills']) == 17
for item in manifest['skills'].values():
    name = item['asset']
    assert re.fullmatch(r'[a-z][a-z0-9-]*_v[0-9_a-zA-Z]+\.zip', name), name
    data = subprocess.check_output(['git', 'show', f'{PIN}:{name}'], cwd=source)
    assert hashlib.sha256(data).hexdigest() == item['sha256'], name
    (assets / name).write_bytes(data)
for name in ('skill-index.json', 'SHA256SUMS', 'SKILL_UPDATER_INSTALL.md'):
    shutil.copyfile(stage / name, assets / name)
assert len(list(assets.iterdir())) == 20
subprocess.run(['sha256sum', '--check', '--strict', 'SHA256SUMS'], cwd=assets, check=True)

def gh(*args, check=True):
    return subprocess.run(['gh', 'release', *args, '--repo', REPO], text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=check)

def release_state():
    return gh('view', TAG, '--json', 'tagName,isDraft,assets,url', check=False)

state = release_state()
if state.returncode != 0:
    if 'release not found' not in state.stderr.lower() and 'http 404' not in state.stderr.lower():
        raise RuntimeError(state.stderr.strip())
    gh('create', TAG, '--target', PIN, '--draft', '--title',
       'L1Work Public Skills 2026-12-10', '--notes-file', str(stage / 'RELEASE_NOTES.md'))
    state = release_state()
    state.check_returncode()
current = json.loads(state.stdout)
assert current['tagName'] == TAG
expected = {f.name: f for f in assets.iterdir()}
present = {a['name'] for a in current['assets']}
assert present <= expected.keys(), sorted(present - expected.keys())
if current['isDraft']:
    missing = [str(expected[n]) for n in sorted(expected.keys() - present)]
    if missing:
        gh('upload', TAG, *missing)
else:
    assert present == expected.keys(), 'unexpected published asset set'
readback = temp / 'l1work-skill-readback'
gh('download', TAG, '--dir', str(readback))
assert set(expected) == {f.name for f in readback.iterdir()}
for name, local in expected.items():
    assert (readback / name).read_bytes() == local.read_bytes(), name
if current['isDraft']:
    gh('edit', TAG, '--draft=false', '--latest')
latest = subprocess.check_output(['gh', 'api', f'repos/{REPO}/releases/latest', '--jq', '.tag_name'], text=True).strip()
assert latest == TAG, latest
verified = release_state()
verified.check_returncode()
public = json.loads(verified.stdout)
assert not public['isDraft'] and len(public['assets']) == len(expected)
print(f'Published and verified {len(expected)} assets at {public["url"]}')
