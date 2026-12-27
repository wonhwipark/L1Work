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
    # Always check the downloaded asset against its published digest.
    subprocess.run(['gh', 'release', 'download', tag, '-R', REPO, '-p', name, '-D', str(folder), '--clobber'],
                   check=True, timeout=300)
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
    check(rel['tag_name'] == 'public-skills-20261227-job-list-0452' and rel['id'] == 499492883, 'baseline moved')
    check(pins.get('job-list_v0_4_52_1227.zip') == '9014a6dbd84dc1800d4fde849ff0e0e57ab543c88e300e86a2f68db57947807c', 'prior ZIP changed')
    check(req['tag'] == 'public-skills-20261227-job-list-0453' and req['updates'] == [{'skill': 'job-list', 'version': '0.4.53', 'zip': 'job-list_v0_4_53_1227.zip', 'sha256': '484af657b97c87f9f17e1f3e67d7346b0151c74b7a60c09b258dda8dca893773'}], 'unexpected request')
    check(json.loads(get(API + '/git/ref/heads/main'))['object']['sha'] == '7857537e79d7a334d19bb8762d51d0e712835996', 'main changed')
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
            check(not f_new, 'candidate test failures: %s' % sorted(f_new)[:20])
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
    with tempfile.TemporaryDirectory() as tmp:
        base = 'https://github.com/' + REPO + '/releases/download/' + req['tag'] + '/'
        for name in ('skill-index.json', 'SHA256SUMS', req['updates'][0]['zip']):
            dest = Path(tmp) / name
            get(base + name, dest)
            check(sha(dest) == pins[name], 'public mismatch ' + name)
            print("PUBLIC_DOWNLOAD_OK", name, sha(dest))
        rows = {line.split()[1]: line.split()[0] for line in (Path(tmp) / 'SHA256SUMS').read_text().splitlines()}
        check(rows == {k:v for k,v in pins.items() if k != 'SHA256SUMS'}, 'bad checksum file')
        check(json.loads((Path(tmp) / 'skill-index.json').read_bytes()) == index, 'bad index file')
    print('RELEASE_VERIFIED', rel['html_url'], 'assets=%d skills=%d' % (len(pins), len(index['skills'])))


if __name__ == '__main__':
    commands = {'verify': (verify, 1), 'publish': (publish, 1), 'bundle': (bundle, 2), 'confirm': (confirm, 1)}
    args = sys.argv[1:]
    check(args and args[0] in commands and len(args) - 1 == commands[args[0]][1], __doc__)
    commands[args[0]][0](*args[1:])
