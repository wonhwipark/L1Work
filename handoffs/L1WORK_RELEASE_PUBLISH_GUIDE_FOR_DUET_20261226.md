# L1Work 스킬 Release 게시 가이드 (Claude Duet용) · 2026-12-26

> **폐기됨 (2027-01-02).** 이 문서(r0001)를 따르지 않는다. 사용자가 게시를 승인하면 Claude가 직접 Release를 만든다. 현재 가이드는 [L1WORK_RELEASE_PUBLISH_GUIDE_r0003_20270102_KST.md](L1WORK_RELEASE_PUBLISH_GUIDE_r0003_20270102_KST.md)이다. 아래는 이력으로만 남긴다.

대상 저장소 `wonhwipark/L1Work`. 작업 환경에서 **Release를 직접 만들 수 없어도**, 브랜치에 파일을 push하면 GitHub Actions가 Release를 만든다. Release 생성 API, 태그 push, 별도 토큰은 필요 없다.

## 0. 시작 전에

- 게시 대상은 항상 **지금의 Latest**를 기준으로 만든다. 작성 시점의 Latest는 `public-skills-20261226-code-analyzer-01510`이다(l1-fix-workflow 1.6.83, code-analyzer 0.15.10, l1-cleanup 0.13.8).
- **l1-fix-workflow 1.6.82는 게시하지 않는다.** `tzdata` 없는 Windows에서 일반 요청이 모두 실패하는 결함이 있어 1.6.83으로 대체해 이미 게시했다.
- 이전에 준비해 둔 업로드 묶음이 있으면 버린다. 오래된 묶음을 올리면 그 뒤에 게시한 버전이 되돌아간다.
- 사용자가 게시를 요청한 스킬만 올린다. 정식 Release는 skill-updater 사용자에게 자동 배포된다.

## 1. 패키지 조건

| 항목 | 조건 |
|---|---|
| 파일명 | `<skill>_v<M>_<m>_<p>_<MMDD>.zip` (예: `l1-cleanup_v0_13_9_1226.zip`) |
| 버전 | `VERSION`, `.skill-release.json`, `skillsilent/manifest.json`, `skillsilent/contract.json`의 `version`·`skill_version`이 **있는 것은 모두 같아야** 한다 |
| 채널 | `.skill-release.json`이 있으면 `channel`은 `stable` |
| 해시 목록 | `PACKAGE_CONTENTS.sha256`(또는 `MANIFEST_SHA256.json`)이 있으면 자신을 뺀 모든 파일과 일치 |
| 버전 순서 | 게시본보다 높아야 한다. 같은 버전으로 내용을 바꿔 올리지 않는다 |
| 내용 | 저장소가 공개다. 사내 경로·계정·토큰·코드·로그를 넣지 않는다 |

## 2. 방법 A — Actions로 게시 (먼저 시도)

1. `main`의 최신 커밋에서 새 브랜치를 만든다. 이름은 `claude/...` 또는 `release/...`.
2. 아래 4종을 **한 커밋**으로 넣는다.

```
.github/workflows/publish-request.yml    ← 부록 B
release-request/publish_release.py       ← 부록 A
release-request/request.json             ← 아래 예시
release-request/<새 ZIP>                  ← 스킬 수만큼
```

`request.json` 예시. 여러 스킬은 `updates`에 나란히 적으면 한 Release로 나간다. `sha256`은 `sha256sum <zip>` 값이다.

```json
{
  "tag": "public-skills-20261226-l1-cleanup-0139",
  "title": "L1 Skills - l1-cleanup 0.13.9",
  "notes": "l1-cleanup 0.13.9 (from 0.13.8). 변경 내용 한두 문장. 확인하지 않은 항목은 NOT_RUN으로 적는다.",
  "updates": [
    {"skill": "l1-cleanup", "version": "0.13.9", "zip": "l1-cleanup_v0_13_9_1226.zip", "sha256": "<64자리>"}
  ]
}
```

3. push 전에 로컬에서 확인한다(`pip install pytest==8.4.2` 필요). `VERIFIED`가 나와야 한다.

```sh
python3 release-request/publish_release.py verify release-request
```

4. push한다. `release-request/**`가 바뀐 push가 워크플로를 시작한다.
5. 결과를 확인한다. `RELEASE_VERIFIED <url>`이 나와야 끝이다. 그 전에는 "게시했다"고 말하지 않는다.

```sh
gh run list --branch <브랜치> --limit 3
gh run view <run id> --log | grep -E "TESTS|new failures|RELEASE_VERIFIED|STOP"
python3 release-request/publish_release.py confirm release-request
```

6. 이 브랜치는 `main`에 병합하지 않는다.

## 3. 방법 B — 워크플로 push가 거부될 때

`refusing to allow ... to create or update workflow` 같은 오류면 방법 A를 반복하지 말고 사용자에게 알린 뒤 아래로 간다. 권한이 전혀 필요 없다.

```sh
python3 release-request/publish_release.py bundle release-request bundle-out
cd bundle-out && zip -q ../upload-bundle.zip * && cd ..
```

`BUNDLE_READY files=N`이 나오면 `upload-bundle.zip`과 함께 출력된 tag·title·notes를 사용자에게 전달한다.

사용자가 할 일:

1. 묶음을 내려받아 **압축을 푼다.** `upload-bundle.zip` 자체를 올리는 것이 아니다.
2. GitHub → L1Work → Releases → **Draft a new release**.
3. Tag에 전달받은 값을 입력하고 *Create new tag on publish*, Target은 `main`.
4. 제목과 설명을 붙여 넣고, 푼 파일을 **전부** 첨부한다. 업로드가 모두 끝난 뒤 개수가 N인지 센다.
5. *Set as the latest release* 선택, *pre-release*는 해제 → Publish.
6. Claude에게 `confirm`을 실행시켜 `RELEASE_VERIFIED`를 확인한다.

묶음을 만든 뒤 다른 게시가 있었으면 묶음을 버리고 다시 만든다.

## 4. STOP 메시지와 대처

| 메시지 | 대처 |
|---|---|
| `... is not newer than published ...` | 이미 게시됐거나 버전이 낮다. 버전을 올린다 |
| `version mismatch ...` | 표시된 파일의 버전을 모두 맞추고 해시 목록을 다시 만든다 |
| `... does not list exactly the files` / `digest mismatch` | 해시 목록을 다시 만든다. `__pycache__`를 ZIP에 넣지 않는다 |
| `sha256 mismatch` | ZIP을 다시 만들었으면 `request.json`의 해시도 갱신한다 |
| `new test failures` | 이번 버전이 만든 실패다. 고친 뒤 다시 push한다. 검사를 끄거나 시험을 지우지 않는다 |
| `tag exists` / `release or draft exists` | 새 tag를 쓴다. 남은 draft는 사용자가 Releases 화면에서 지운다 |
| `Latest changed` | 다른 게시가 끼어들었다. draft를 지우고 다시 실행한다 |

이 가이드의 `verify`·`bundle`은 l1-cleanup 0.13.8을 바탕으로 만든 모의 0.13.9로 시험했다. **방법 A의 `publish` 단계와 워크플로는 이 형태로 Actions에서 실행해 본 적이 없다.** 처음 실행 때 로그를 끝까지 확인한다. 새 스킬 추가와 스킬 삭제는 지원하지 않는다.

## 부록 A. `release-request/publish_release.py`

```python
# -*- coding: utf-8 -*-
"""Publish skill updates as the next stable Latest release of wonhwipark/L1Work.

    python publish_release.py verify  <request-dir>           # package checks + old/new tests
    python publish_release.py publish <request-dir>           # GitHub Actions only (needs gh + token)
    python publish_release.py bundle  <request-dir> <out-dir> # no permission needed: files to upload by hand
    python publish_release.py confirm <request-dir>           # after publishing: check the public release

<request-dir> holds request.json and the new ZIP files. Standard library only
(pytest is needed for the test comparison in `verify`).
"""
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

REPO = 'wonhwipark/L1Work'
API = 'https://api.github.com/repos/' + REPO
MADE = ('skill-index.json', 'SHA256SUMS')


def check(ok, msg):
    if not ok:
        raise SystemExit('STOP: ' + msg)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def get(url, dest=None):
    headers = {'User-Agent': 'skill-release'}
    token = os.environ.get('GH_TOKEN', '')
    if url.startswith('https://api.github.com/') and token and token != 'proxy-injected':
        headers['Authorization'] = 'Bearer ' + token
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=90) as r:
                data = r.read()
            break
        except OSError:
            if attempt == 5:
                raise
            time.sleep(5 * (attempt + 1))
    if dest is None:
        return data
    Path(dest).write_bytes(data)


def latest():
    rel = json.loads(get(API + '/releases/latest'))
    return rel, {a['name']: a['digest'].split(':', 1)[1] for a in rel['assets']}


def fetch_asset(tag, pins, name, folder):
    dest = Path(folder) / name
    get('https://github.com/%s/releases/download/%s/%s' % (REPO, tag, name), dest)
    check(sha(dest) == pins[name], 'download digest mismatch: ' + name)
    return dest


def load_request(folder):
    folder = Path(folder).resolve()
    req = json.loads((folder / 'request.json').read_text(encoding='utf-8'))
    check(req.get('tag') and req.get('title') and req.get('notes') and req.get('updates'),
          'request.json needs tag, title, notes, updates')
    names = [u['skill'] for u in req['updates']]
    check(len(names) == len(set(names)), 'duplicate skill in updates')
    for u in req['updates']:
        check(Path(u['zip']).name == u['zip'] and u['zip'].endswith('.zip'), 'zip must be a file name')
        check((folder / u['zip']).is_file(), 'missing ' + u['zip'])
        check(sha(folder / u['zip']) == u['sha256'].lower(), 'sha256 mismatch: ' + u['zip'])
    return folder, req


def number(version):
    check(all(p.isdigit() for p in version.split('.')), 'stable versions are digits and dots: ' + version)
    return tuple(int(p) for p in version.split('.'))


def safe_extract(path, dest):
    with zipfile.ZipFile(path) as z:
        check(z.testzip() is None, 'CRC error: ' + str(path))
        names = z.namelist()
        check(len(names) == len({n.lower() for n in names}), 'duplicate entries')
        for i in z.infolist():
            check(not i.filename.startswith('/') and '..' not in PurePosixPath(i.filename).parts
                  and chr(92) not in i.filename and not stat.S_ISLNK(i.external_attr >> 16),
                  'unsafe entry: ' + i.filename)
        z.extractall(dest)
    tops = {n.split('/')[0] for n in names}
    return Path(dest) / tops.pop() if len(tops) == 1 else Path(dest)


def check_package(root, update):
    name, version = update['skill'], update['version']
    declared = []
    meta = root / '.skill-release.json'
    if meta.is_file():
        m = json.loads(meta.read_text(encoding='utf-8'))
        declared.append(('.skill-release.json', m.get('version')))
        check(m.get('name', name) == name, 'package name is %s' % m.get('name'))
        check(m.get('channel', 'stable') == 'stable', 'channel must be stable, is %s' % m.get('channel'))
    if (root / 'VERSION').is_file():
        declared.append(('VERSION', (root / 'VERSION').read_text(encoding='utf-8').strip()))
    for f in ('skillsilent/manifest.json', 'skillsilent/contract.json'):
        if (root / f).is_file():
            m = json.loads((root / f).read_text(encoding='utf-8'))
            for key in ('skill_version', 'version'):
                if isinstance(m.get(key), str):
                    declared.append((f + ':' + key, m[key]))
    check(declared, 'no version declaration in ' + name)
    wrong = [d for d in declared if d[1] != version]
    check(not wrong, 'version mismatch, expected %s: %s' % (version, wrong))
    files = {p.relative_to(root).as_posix(): p for p in root.rglob('*') if p.is_file()}
    for manifest in ('PACKAGE_CONTENTS.sha256', 'MANIFEST_SHA256.json'):
        if manifest not in files:
            continue
        text = files[manifest].read_text(encoding='utf-8')
        if manifest.endswith('.json'):
            rows = json.loads(text)
        else:
            rows = {}
            for line in text.splitlines():
                if line.strip():
                    digest, _, rel = line.partition('  ')
                    rows[rel.lstrip('*')] = digest
        check(set(rows) == set(files) - {manifest}, manifest + ' does not list exactly the files')
        bad = [n for n, d in rows.items() if sha(files[n]) != d.lower()]
        check(not bad, manifest + ' digest mismatch: %s' % bad[:5])


def run_tests(root, kernel):
    """Run each test file on its own; return the set of failing test ids."""
    def one(f):
        with tempfile.TemporaryDirectory() as home:
            xml = Path(home) / 'r.xml'
            env = dict(os.environ, HOME=home, USERPROFILE=home, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1',
                       PYTHONPATH=os.pathsep.join([str(root), str(root / 'scripts'), str(kernel)]))
            env.pop('GH_TOKEN', None)
            env.pop('GITHUB_TOKEN', None)
            try:
                subprocess.run([sys.executable, '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
                                '--junitxml', str(xml), str(f)], cwd=root, env=env, timeout=240,
                               capture_output=True)
                failed = set()
                for c in ET.parse(xml).getroot().iter('testcase'):
                    if any(x.tag in ('failure', 'error') for x in c):
                        failed.add(f.name + '::' + c.get('name', ''))
                return failed
            except (subprocess.TimeoutExpired, OSError, ET.ParseError):
                return {f.name + '::<no result>'}
    files = sorted((root / 'tests').glob('test_*.py'))
    with ThreadPoolExecutor(max_workers=4) as pool:
        return len(files), set().union(set(), *pool.map(one, files))


def baseline(folder, req):
    rel, pins = latest()
    work = Path(folder)
    index = json.loads(fetch_asset(rel['tag_name'], pins, 'skill-index.json', work).read_bytes())
    check(index['schema_version'] == 1, 'unknown index schema')
    check(rel['tag_name'] != req['tag'], 'tag is already Latest')
    for u in req['updates']:
        cur = index['skills'].get(u['skill'])
        check(cur is not None, u['skill'] + ' is not in the index (adding a new skill is not supported)')
        check(number(u['version']) > number(cur['version']),
              '%s %s is not newer than published %s' % (u['skill'], u['version'], cur['version']))
        check(u['zip'] not in pins, u['zip'] + ' already exists in Latest')
    return rel, pins, index


def verify(folder):
    folder, req = load_request(folder)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        rel, pins, index = baseline(t, req)
        print('BASE', rel['tag_name'])
        kname = index['skills']['work-ledger-kernel']['asset']
        kzip = fetch_asset(rel['tag_name'], pins, kname, t)
        for u in req['updates']:
            new = safe_extract(folder / u['zip'], t / 'new' / u['skill'])
            check_package(new, u)
            print('PACKAGE_OK', u['skill'], u['version'])
            if not (new / 'tests').is_dir():
                print('NO_TESTS', u['skill'])
                continue
            old_name = index['skills'][u['skill']]['asset']
            old = safe_extract(fetch_asset(rel['tag_name'], pins, old_name, t), t / 'old' / u['skill'])
            # Some tests expect the Kernel as a sibling folder named work-ledger-kernel.
            for side in (new, old):
                kernel = side.parent / 'work-ledger-kernel'
                if side.name != 'work-ledger-kernel':
                    safe_extract(kzip, kernel)
            n_old, f_old = run_tests(old, old.parent / 'work-ledger-kernel')
            n_new, f_new = run_tests(new, new.parent / 'work-ledger-kernel')
            fresh = sorted(f_new - f_old)
            print('TESTS', u['skill'], 'old files=%d failed=%d / new files=%d failed=%d / new failures=%d'
                  % (n_old, len(f_old), n_new, len(f_new), len(fresh)))
            check(not fresh, 'new test failures: %s' % fresh[:20])
    print('VERIFIED')


def build(folder, req, out):
    """Write the complete asset set of the next release into an empty folder."""
    rel, pins, index = baseline(tempfile.mkdtemp(), req)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    check(not any(out.iterdir()), 'out-dir must be empty')
    skills = index['skills']
    replaced = {skills[u['skill']]['asset'] for u in req['updates']}
    for name in pins:
        if name not in replaced and name not in MADE:
            fetch_asset(rel['tag_name'], pins, name, out)
    for u in req['updates']:
        shutil.copyfile(folder / u['zip'], out / u['zip'])
        skills[u['skill']] = dict(version=u['version'], revision=1, channel='stable', asset=u['zip'],
                                  sha256=u['sha256'].lower())
    for key in ('tag', 'tag_name', 'release_tag'):
        if index.get(key) == rel['tag_name']:
            index[key] = req['tag']
    (out / 'skill-index.json').write_bytes((json.dumps(index, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    for item in skills.values():
        check(sha(out / item['asset']) == item['sha256'].lower(), 'index digest: ' + item['asset'])
    files = sorted(out.iterdir())
    sums = ''.join('%s  %s\n' % (sha(f), f.name) for f in files if f.name != 'SHA256SUMS')
    (out / 'SHA256SUMS').write_bytes(sums.encode('utf-8'))
    expected = {f.name: sha(f) for f in out.iterdir()}
    check(len(expected) == len(pins), 'asset count changed: %d -> %d' % (len(pins), len(expected)))
    return rel, expected


def bundle(folder, out):
    folder, req = load_request(folder)
    rel, expected = build(folder, req, out)
    print('BUNDLE_READY files=%d base=%s' % (len(expected), rel['tag_name']))
    print('tag  :', req['tag'])
    print('title:', req['title'])
    print('notes:', req['notes'])
    print('out  :', Path(out).resolve())


def gh(*args):
    return subprocess.check_output(['gh', *args], text=True, encoding='utf-8').strip()


def publish(folder):
    folder, req = load_request(folder)
    tag = req['tag']
    check(not gh('api', 'repos/%s/git/matching-refs/tags/%s' % (REPO, tag), '--jq', '.[].ref'), 'tag exists')
    check(not gh('api', '--paginate', 'repos/%s/releases?per_page=100' % REPO, '--jq',
                 '.[]|select(.tag_name=="%s")|.id' % tag), 'release or draft exists')
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / 'out'
        base, expected = build(folder, req, out)

        def match(release):
            have = {a['name']: a['digest'] for a in release['assets']}
            check(have == {n: 'sha256:' + d for n, d in expected.items()}, 'uploaded assets differ')

        gh('release', 'create', tag, '-R', REPO, '--draft', '--target', gh_head(),
           '--title', req['title'], '--notes', req['notes'], *map(str, sorted(out.iterdir())))
        draft = next(r for r in json.loads(gh('api', 'repos/%s/releases?per_page=100' % REPO))
                     if r['tag_name'] == tag)
        match(draft)
        check(latest()[0]['id'] == base['id'], 'Latest changed while preparing; delete the draft and rerun')
        gh('release', 'edit', tag, '-R', REPO, '--draft=false', '--prerelease=false', '--latest')
    confirm(folder)


def gh_head():
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()


def confirm(folder):
    folder, req = load_request(folder)
    for attempt in range(8):
        rel, pins = latest()
        if rel['tag_name'] == req['tag']:
            break
        time.sleep(15)
    check(rel['tag_name'] == req['tag'], 'Latest is %s, expected %s' % (rel['tag_name'], req['tag']))
    check(not rel['draft'] and not rel['prerelease'], 'release is draft or prerelease')
    with tempfile.TemporaryDirectory() as t:
        index = json.loads(fetch_asset(rel['tag_name'], pins, 'skill-index.json', t).read_bytes())
    for name, item in index['skills'].items():
        check(pins.get(item['asset']) == item['sha256'].lower(), 'index does not match asset: ' + name)
    for u in req['updates']:
        item = index['skills'][u['skill']]
        check(item['version'] == u['version'] and item['sha256'] == u['sha256'].lower(), 'not updated: ' + u['skill'])
    print('RELEASE_VERIFIED', rel['html_url'], 'assets=%d skills=%d' % (len(pins), len(index['skills'])))


if __name__ == '__main__':
    commands = {'verify': (verify, 1), 'publish': (publish, 1), 'bundle': (bundle, 2), 'confirm': (confirm, 1)}
    args = sys.argv[1:]
    check(args and args[0] in commands and len(args) - 1 == commands[args[0]][1], __doc__)
    commands[args[0]][0](*args[1:])
```

## 부록 B. `.github/workflows/publish-request.yml`

```yaml
name: Publish release request
on:
  push:
    branches: ['release/**', 'claude/**']
    paths: ['release-request/**']
concurrency:
  group: l1work-public-skill-release
  cancel-in-progress: false
permissions:
  contents: read
jobs:
  check:
    if: github.repository == 'wonhwipark/L1Work'
    runs-on: ubuntu-latest
    timeout-minutes: 40
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - name: Check packages and compare tests with the published version
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          python3 -m venv "$RUNNER_TEMP/venv"
          "$RUNNER_TEMP/venv/bin/pip" install pytest==8.4.2
          "$RUNNER_TEMP/venv/bin/python" release-request/publish_release.py verify release-request
  publish:
    needs: check
    permissions:
      contents: write
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - name: Publish as Latest and read it back
        env:
          GH_TOKEN: ${{ github.token }}
        run: python3 release-request/publish_release.py publish release-request
```
