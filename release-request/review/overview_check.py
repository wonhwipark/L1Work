"""Work overview through the packaged Viewer and the Linux connector. Synthetic data only.
argv: viewer_release_dir workflow_parent kernel_root connector_dir [out.json]"""
import hashlib, io, json, os, shutil, sys, tempfile
from pathlib import Path
rel, wf, kr, con = sys.argv[1:5]
sys.dont_write_bytecode = True
sys.path[:0] = [con, rel + '/integration', wf, kr, kr + '/tests']
import test_attempt_history_v0752 as T
import attempt_read, viewer_run_link as V
os.environ['L1_PC_LEDGER_WRITER'] = '1'
N = [0]
def check(ok, why=''):
    N[0] += 1
    if not ok: raise AssertionError(why)
root = Path(tempfile.mkdtemp()); b = T.Base(); b.dir = root / 'src'; b.dir.mkdir(); b.n = 0; b.sd = None
b.k = k = T.WorkLedgerKernel(root / 'l'); (root / 'l' / 'analysis_runs').mkdir(parents=True, exist_ok=True)
TITLE = 'SOC-900001 · TX 전력 복귀 지연'
b.w = W = k.work_create(TITLE, profile='BUG')['work_id']
class P:
    show_attempts = True; show_overview = True; hide = set(); docs = None
    user = staticmethod(lambda e: 'u'); scope = staticmethod(lambda u: 'S')
    work_ids = staticmethod(lambda u: {x['work_id'] for x in k.work_list(limit=50, snapshot=False)['items']})
    can_read = staticmethod(lambda u, w, i: i not in P.hide)
    documents = staticmethod(lambda u, w, can: P.docs(w, can) if callable(P.docs) else (P.docs or []))
EMPTY = set()
def call(w=None, method='GET'):
    w = w or W; EMPTY.add(w)
    app = V.make_app(k, P, rel + '/dist/work/index.html', verified_empty=EMPTY); got = []
    body = b''.join(app({'REQUEST_METHOD': method, 'PATH_INFO': '/work-test/api/detail', 'QUERY_STRING': f'work_id={w}&scope=S'}, lambda s, h: got.append(int(s.split()[0]))))
    return got[0], json.loads(body)
def view(w=None):
    c, d = call(w); check(c == 200 and d['status'] in ('ok', 'partial'), (c, d)); return d['detail']
def ov(w=None): return view(w)['overview']
def snap(): return {str(p.relative_to(root / 'l')): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root / 'l').rglob('*')) if p.is_file() and p.suffix != '.lock'}
work = lambda **m: {'privacy_class': 'WORK', **m}
rca = lambda text, **m: work(analysis={'rca_status': 'CONFIRMED', 'root_cause': text, 'confirmed_by': 'tl'}, **m)
# no attempts yet, purpose equals the title
o = ov(); check(o['goal'] == '' and o['cause_level'] == 'NONE' and o['todo']['items'] == [] and o['tries'] == [], o)
sym = b.say('CURRENT_STATE', '접수', metadata=work(issue={'symptom': 'BLER < 10% 이지만 a_b|c [x](y) <b>낮음</b> (n66 · n41)', 'impact': '속도 저하'}))
o = ov(); check(o['symptom'] == 'BLER < 10% 이지만 a_b|c [x](y) <b>낮음</b> (n66 · n41)' and o['impact'] == '속도 저하', o)
first = b.say('NEXT_ACTION', '재현 로그 확보'); check(ov()['todo']['items'] == ['재현 로그 확보'])
b.three()
o = ov(); check([x['design'] for x in o['tries']] == ['', 'CHANGED', 'SAME'] and all(x['files'] == 1 for x in o['tries']), o)
# hypothesis, then a confirmed cause recorded outside the adoption
b.say('DISCUSSION_CANDIDATE', '저장값 추정', metadata=work(category='HYPOTHESIS')); o = ov(); check(o['cause_level'] == 'HYPOTHESIS' and o['cause'] == '저장값 추정', o)
c1 = b.say('DECISION', '원인 확정', metadata=rca('갱신이 겹침', topic_id='원인')); o = ov(); check((o['cause'], o['cause_level'], o['status']) == ('갱신이 겹침', 'CONFIRMED', 'ok'), o)
b.save(operation='ADOPT', attempt=3); o = ov(); check(o['cause'] == '갱신이 겹침' and o['cause_level'] == 'CONFIRMED', o)
second = b.say('NEXT_ACTION', '장비 회귀 시험'); check(ov()['todo']['items'] == ['장비 회귀 시험'])
b.k.work_docs_export(str(root / 'd1') if (root / 'd1').mkdir() is None else '', work_id=W)
readme = (root / 'd1' / 'works' / W / 'README.md').read_text().split('시도별 상세')[0]
check('갱신이 겹침' in readme and '장비 회귀 시험' in readme)
# hidden sources: no text leaks and the summary says it is incomplete
P.hide = {c1}; d = view(); o = d['overview']; check('갱신이 겹침' not in json.dumps(d, ensure_ascii=False) and o['cause_level'] == 'PARTIAL' and o['status'] == 'partial', o)
P.hide = {second}; d = view(); o = d['overview']; check('장비 회귀 시험' not in json.dumps(d, ensure_ascii=False) and o['status'] == 'partial', o)
P.hide = {sym}; d = view(); check('속도 저하' not in json.dumps(d, ensure_ascii=False) and d['overview']['status'] == 'partial'); P.hide = set()
# conflict, then a correction that the user may not open still removes the cause
c2 = b.say('DECISION', '다른 원인', metadata=rca('필터 지연', topic_id='원인2')); check(ov()['cause_level'] == 'CONFLICT')
fix = k.work_context_event(W, 'CORRECTION', '필터 지연은 아님', target_event_id=c2)['event']['event_id']
o = ov(); check((o['cause'], o['cause_level']) == ('갱신이 겹침', 'CONFIRMED'), o)
P.hide = {fix}; o = ov(); check('필터 지연' not in o['cause'] and o['cause_level'] == 'CONFIRMED', o); P.hide = set()
# private events never show
b.say('NEXT_ACTION', '비공개 할 일', metadata={'privacy_class': 'TL_PRIVATE'}); check('비공개' not in json.dumps(view(), ensure_ascii=False))
# notes and adoption text; the newest remaining task wins in both directions
b.save(operation='NOTE', attempt=2, why='겹침 방지', failure_reason='경계 누락', learned='전환도 막아야 함', carry_over='보류 추가')
b.save(operation='ADOPT', attempt=3, cause='갱신이 겹침', remaining='채택 때 남긴 일'); o = ov()
check(o['todo']['items'] == ['채택 때 남긴 일'] and o['tries'][1]['next'] == '보류 추가' and o['cause_level'] == 'CONFIRMED', o)
b.say('NEXT_ACTION', '더 새로운 일'); check(ov()['todo']['items'] == ['더 새로운 일'])
k.tl_continuity().checkpoint(W, summary='중간 정리', next_actions=['1', '2', '3', '4', '5', '6'], revisit_at='2027-01-05')
o = ov(); check(o['todo']['items'] == list('12345') and o['todo']['more'] == 1 and o['todo']['due'] == '2027-01-05', o)
b.save(operation='ADOPT', attempt=3, cause='다르게 적은 원인'); o = ov(); check((o['cause'], o['cause_level']) == ('다르게 적은 원인', 'ADOPTED'), o)
k.work_set_goal(W, '해제 직후 정상 상한으로 돌아온다'); check(ov()['goal'] == '해제 직후 정상 상한으로 돌아온다')
k.work_set_goal(W, 'TX 전력 복귀 지연'); check(ov()['goal'] == '', '제목과 같은 목표')
# technical decisions already in the README, and the reason of each attempt
o = ov(); check([x['text'] for x in o['decisions']['items']] == ['원인 확정', 'B안으로 하자', 'A안으로 하자'], o['decisions'])
check(all(x['before_final'] for x in o['decisions']['items']) and not o['decisions']['conflict'])
check([(x['why'], x['source'][:5]) for x in o['tries']] == [('A안으로 하자', '당시 결정'), ('겹침 방지', ''), ('', '')], o['tries'])
P.hide = {b.db}; d = view(); check('B안으로 하자' not in json.dumps(d, ensure_ascii=False) and d['overview']['status'] == 'partial'); P.hide = set()
P.hide = {b.da}; d = view(); check('A안으로 하자' not in json.dumps(d, ensure_ascii=False) and d['overview']['tries'][0]['why'] == ''); P.hide = set()
late = b.say('DECISION', '재시험 뒤 기본값 유지', metadata=work(rationale='회귀 위험', topic_id='t9')); o = ov()
check((o['decisions']['items'][0]['text'], o['decisions']['items'][0]['reason'], o['decisions']['items'][0]['before_final']) == ('재시험 뒤 기본값 유지', '회귀 위험', False), o['decisions'])
check(o['decisions']['more'] == 1 and '목표 변경' not in json.dumps(o['decisions'], ensure_ascii=False))
twin = b.say('DECISION', '기본값 변경', metadata=work(topic_id='t9')); check(ov()['decisions']['conflict'] is True)
b.say('CORRECTION', '취소', target_event_id=twin); check(ov()['decisions']['conflict'] is False)
b.say('DECISION', '보류안', metadata=work(decision_status='PROPOSED')); b.say('DECISION', '비공개 결정', metadata={'privacy_class': 'TL_PRIVATE'})
check(ov()['decisions']['items'][0]['text'] == '재시험 뒤 기본값 유지' and '비공개 결정' not in json.dumps(view(), ensure_ascii=False))
if hasattr(k.attempt_history(), 'work_gaps'):
    b.save(operation='ADOPT', attempt=3, reason='경계 전환도 막음', headline='전환 중 갱신 보류'); b.save(operation='NOTE', attempt=3, change='시점만 옮김')
    o = ov(); check(o['headline'] == '전환 중 갱신 보류' and o['reason'] == '경계 전환도 막음' and o['tries'][2]['change'] == '시점만 옮김' and o['cause'] == '다르게 적은 원인', o)
    linked = k.attempt_history().read(W)['attempts'][0]['linked']; check(linked['why'] == o['tries'][0]['why'] and linked['source'] == o['tries'][0]['source'])
# documents
docs = root / 'docs'; docs.mkdir(); k.work_docs_export(str(docs), work_id=W); folder = docs / 'works' / W
seen = []; can_open = [lambda r: True]
P.docs = lambda w, can: V.work_documents(docs, '/workspace', w, lambda r: seen.append(r) or can_open[0](r), can)
o = ov(); labels = [d['label'] for d in o['documents']]
check({'README', '문서 안내', '논의와 원인', '시도 이력', '수정 노트'} <= set(labels) and '요구사항' not in labels, labels)
check(all(d['path'].startswith(f'/workspace/works/{W}/') for d in o['documents']))
from urllib.parse import unquote
check(all((docs / unquote(d['path'])[len('/workspace/'):]).is_file() for d in o['documents']))
can_open[0] = lambda r: r == 'README.md'; check([d['label'] for d in ov()['documents']] == ['README'])
can_open[0] = lambda r: 1; check(ov()['documents'] == [], 'only True opens'); can_open[0] = lambda r: True
m = json.loads((folder / 'state/artifact_publish_map.json').read_text()); eid = m['entries'][0]['evidence_id']
(folder / 'artifacts/analysis').mkdir(); (folder / 'artifacts/analysis/원인 분석__1.md').write_text('x'); (folder / 'out.md').write_text('x')
m['entries'] += [{'evidence_id': eid, 'published_path': p} for p in ('artifacts/analysis/원인 분석__1.md', 'artifacts/analysis/../../out.md', 'out.md', 'artifacts/analysis/none.md')]
(folder / 'state/artifact_publish_map.json').write_text(json.dumps(m))
found = [d for d in ov()['documents'] if d['label'] == '원인 분석']; check(len(found) == 1 and found[0]['group'] == '분석')
check(not any('out.md' in d['path'] for d in ov()['documents']))
P.hide = {eid}; check('원인 분석' not in [d['label'] for d in ov()['documents']]); P.hide = set()
(folder / 'HOLD').write_text('x'); (folder / 'MSC_VIEW.md').symlink_to(folder / 'HOLD'); check('MSC' not in [d['label'] for d in ov()['documents']])
good = {'group': '설계', 'label': 'HLD', 'path': 'https://docs.example/w/1.md'}
bad = ['x', {**good, 'x': 1}, {**good, 'group': '기타'}, *({**good, 'path': p} for p in ('javascript:alert(1)', '//evil/x', 'http://a/b', '/a/../b', '/a/%2e%2e/b', '/a/%252e/b', '/a%5cb', '/a?x=1', 'https://u@h/x', '/a"b', '/a%0ab'))]
check(attempt_read.documents([good, *bad]) == [good], attempt_read.documents([good, *bad]))
# changing links or permission during the read
flip = [0]
def moving(w, can): flip[0] += 1; return [{**good, 'path': f'/v{flip[0]}'}]
P.docs = moving; check(call()[0] == 409); P.docs = None
orig = attempt_read.overview
def revoke(*a): r = orig(*a); P.hide = {c1}; return r
attempt_read.overview = revoke; check(call()[0] == 403); P.hide = set(); attempt_read.overview = orig
# the switch: off means exactly the previous answer
P.show_overview = False; d = view(); check('overview' not in d and 'attempts' in d)
P.show_overview = 1; check('overview' not in view()); P.show_overview = True
P.show_attempts = False; d = view(); check('overview' not in d and 'attempts' not in d); P.show_attempts = True
before = snap(); view(); check(call(method='POST')[0] == 405 and snap() == before, 'read only')
if len(sys.argv) > 5: Path(sys.argv[5]).write_text(json.dumps(view(), ensure_ascii=False))
shutil.rmtree(root); print('PASS overview', N[0], 'checks')
