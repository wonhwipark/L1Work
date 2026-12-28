"""Attempt view of one packaged Viewer with one Workflow/Kernel pair, synthetic data only.
argv: viewer_integration workflow_pkg_parent kernel_root [out.json]"""
import hashlib, json, os, sys, tempfile, time
from pathlib import Path
integ, wf, kr = sys.argv[1:4]
sys.dont_write_bytecode = True
sys.path[:0] = [integ, wf, kr]
os.environ['L1_PC_LEDGER_WRITER'] = '1'
from work_ledger_kernel.kernel import WorkLedgerKernel
from work_ledger_kernel.util import canonical_json_bytes, sha256_bytes
import attempt_read, boundary, viewer_read, work_ledger_kernel
NEW = hasattr(WorkLedgerKernel, 'attempt_history')
root = Path(tempfile.mkdtemp()); k = WorkLedgerKernel(root / 'l')
W = 'DEMO-1'; k.new(W, 'BUG', '가상 TX 오류')
CH = {n: 'E-%012x' % n for n in (1, 2, 3)}; TE = {n: 'E-%012x' % (n + 16) for n in (1, 2, 3)}
def spec(name):
    r = k.load_record(W)
    r['spec'] = {"goal": name, "scope": {"source": ["src/*.cpp"], "test": ["tests/*.cpp"]}, "change_anchors": [{"id": "A1", "observable": "tx_power", "expected_before": 0, "expected_after": 1, "oracle_kind": "field_value"}],
                 "protect_oracles": [{"id": "P1", "target": "regression_suite", "expected": "PASS"}], "constraints": [], "design_ref": None, "behavior_delta_refs": []}
    r['spec_digest'] = sha256_bytes(canonical_json_bytes(r['spec'])); k.storage.record_path(W).write_text(json.dumps(r))
def ev(eid, kind, rev, body, summary):
    time.sleep(.002); r = k.load_record(W); data = json.dumps(body).encode(); p = k.storage.evidence_dir(W) / (eid + '.json'); p.write_bytes(data)
    from work_ledger_kernel.util import utc_now
    row = {'id': eid, 'kind': kind, 'stage': 'verify' if kind == 'eval_after' else 'implement', 'path': 'evidence/' + p.name, 'sha256': hashlib.sha256(data).hexdigest(),
           'code_rev': rev, 'spec_digest': r.get('spec_digest'), 'summary': summary, 'created_at': utc_now(), 'provider': 'fixture', 'provider_version': '1',
           'confidence_state': 'HUMAN_CONFIRMED', 'verification_result': body.get('result'), 'test_ids': body.get('test_ids', [])}
    r['evidence_index'].append(row); k.storage.record_path(W).write_text(json.dumps(r))
def say(kind, text, **m): time.sleep(.002); return k.work_context_event(W, kind, text, **m)['event']['event_id']
def attempt(n, how, res):
    ev(CH[n], 'change_provenance', 'c%d' % n, {'changed_files': ['a.cpp']}, how); ev(TE[n], 'eval_after', 'c%d' % n, {'result': res, 'test_ids': ['T1']}, '시험 ' + res)
spec('A'); attempt(1, 'A안 | 초기화', 'FAIL'); f1 = say('ATTEMPT_FAILED', '초기화만으로는 재발 <b>x</b>')
spec('B'); attempt(2, 'B안 시점 이동', 'FAIL'); f2 = say('ATTEMPT_FAILED', '경계 조건 빠짐'); attempt(3, 'B안 보완', 'PASS')
mount = boundary.IsolatedWork(k); assert mount.ready
def call(**extra):
    g = {'allowed': True, 'scope': 'S', 'work_ids': [W], 'fields': ['title'], 'complete': True}
    a = {'allowed': True, 'complete': True, 'scope': 'S', 'work_id': W, 'revision': k.work_read_revision(W)['revision'], 'run_id': 'RUN-1',
         'fields': ['title', 'next'], 'event_ids': [], 'evidence_ids': []}
    acc = extra.pop('access', None); a.update(extra)
    code, _, body = mount.read(lambda: g, acc(a) if acc else lambda w: json.loads(json.dumps(a)), method='GET', resource='detail', query_string='scope=S&work_id=' + W)
    return code, json.loads(body)
def snap(): return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and p.suffix != '.lock'}
F = {'fields': ['title', 'next', 'attempts']}
before = snap(); out = {}
base = call()
assert base[0] == 200 and 'attempts' not in base[1]['detail'], base
ids = attempt_read.source_ids(k, W)
if not NEW:
    assert ids == [] and call(**F, attempt_sources=[CH[1]]) == base and snap() == before
    print('PASS old pair keeps the previous detail', work_ledger_kernel.__version__); sys.exit()
assert set(ids) == {CH[1], TE[1], f1, CH[2], TE[2], f2, CH[3], TE[3]}, ids
def att(src, **kw): 
    c, d = call(**F, attempt_sources=src, **kw); assert c == 200, d; return d['detail'].get('attempts')
assert call(**F) == base and call(attempt_sources=ids) == base and call(**F, attempt_sources='x') == base  # both grants needed
a = att(ids); out['candidate'] = a
assert a['status'] == 'ok' and a['final']['state'] == 'CANDIDATE' and a['final']['remaining'] == '최종안으로 채택할지 결정'
assert [(x['number'], x['result'], x['reason']) for x in a['items']] == [(1, 'FAIL', '초기화만으로는 재발 <b>x</b>'), (2, 'FAIL', '경계 조건 빠짐'), (3, 'PASS', '')], a
assert a['items'][0]['approach'] == 'A안 | 초기화'
for hide in ids:  # each unapproved source hides its attempt and leaks no text
    p = att([i for i in ids if i != hide]); n = 1 if hide in (CH[1], TE[1], f1) else 2 if hide in (CH[2], TE[2], f2) else 3
    assert p['status'] == 'partial' and n not in [x['number'] for x in p['items']], hide
    assert ('경계 조건 빠짐' not in json.dumps(p, ensure_ascii=False)) == (n == 2)
    assert (p['final'] == {'state': 'UNKNOWN'}) == (n == 3)
assert snap() == before
h = k.attempt_history()
def save(**p): q = h.preview(W, p); return h.apply(W, p, digest=q['digest'], actor='tl', session_id='s1', approve_record=True)
save(operation='NOTE', attempt=2, why='1차에서 원인 이동', learned='방향은 맞음')
ids2 = attempt_read.source_ids(k, W); e = save(operation='ADOPT', attempt=3, cause='갱신 시점이 늦음', fix='갱신을 앞으로', remaining='장비 재시험')['event_id']
p = att(ids2); assert p['final'] == {'state': 'UNKNOWN'} and '갱신 시점이 늦음' not in json.dumps(p, ensure_ascii=False)
ids = attempt_read.source_ids(k, W); assert e in ids
before = snap(); a = att(ids); out['adopted'] = a
assert a['final'] == {'number': 3, 'result': 'PASS', 'earlier_failures': 0, 'reported': False, 'warnings': [], 'state': 'ADOPTED', 'cause': '갱신 시점이 늦음', 'fix': '갱신을 앞으로', 'remaining': '장비 재시험'}, a
assert a['items'][1]['why'] == '1차에서 원인 이동' and a['items'][1]['learned'] == '방향은 맞음'
# same facts as the README first screen
d = root / 'docs'; d.mkdir(); k.work_docs_export(str(d), work_id=W); readme = (d / 'works' / W / 'README.md').read_text()
for t in ('최종 내용 (3차 채택)', '갱신 시점이 늦음', '갱신을 앞으로', '장비 재시험', '경계 조건 빠짐', 'B안 보완'): assert t in readme.split('시도별 상세')[0]
# permission withdrawn during the read, or the ledger changing during the read
def flip(a):
    n = [0]
    def f(w): n[0] += 1; return json.loads(json.dumps(a)) if n[0] < flip.at else {'allowed': False}
    return f
seen = set()
for at in range(1, 7): flip.at = at; c, x = call(**F, attempt_sources=ids, access=flip); seen.add(c); assert c == 403 or at > 3, (at, c)
assert 200 in seen and 403 in seen
orig = attempt_read.project
def racing(*z): r = orig(*z); say('CURRENT_STATE', '동시 변경'); return r
attempt_read.project = racing; c, x = call(**F, attempt_sources=ids); attempt_read.project = orig; assert (c, x['status']) == (409, 'mismatch')
# private or rejected sources never show even when an ID was approved by mistake
r = k.load_record(W); r['evidence_index'][2]['private'] = True; k.storage.record_path(W).write_text(json.dumps(r)); p = att(ids); assert 2 not in [x['number'] for x in p['items']] and p['status'] == 'partial'
if len(sys.argv) > 4: Path(sys.argv[4]).write_text(json.dumps(out, ensure_ascii=False))
print('PASS attempt view', work_ledger_kernel.__version__)
