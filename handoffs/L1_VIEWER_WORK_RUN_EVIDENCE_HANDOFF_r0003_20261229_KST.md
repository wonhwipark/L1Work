# Work 상세에서 최종안과 근거 확인하기 · Linux 연결부 격리 시험

**r0003 · 2026-12-29 KST · L1-WORKSPACE-RAG-20261111-001 · 업무 GPT 및 Linux 실행 담당자용**

**이번 목표**　서로 다른 시도가 세 번 이상 기록된 업무를 열고 30초 안에 최종 채택안, 앞선 실패 이유, 남은 일을 답할 수 있어야 한다. 현재 분석의 상태와 근거는 해당 실행 기준으로 확인한다. 예를 들어 1차를 채택하고 2차 분석이 실패했다면 비교표에는 1차 채택을, 현재 판단에는 2차 실패를 표시한다. 1차의 근거를 2차에 붙이지 않는다.

**현재 단계**　09·13행 사전 확인 완료. 연결부 예시와 합성 시험 결과를 인계한다. 다음 회신은 현장 격리 시험의 **10·14행**이다. 기존 서비스, Today의 메모와 이동 경로, Knowledge, 공식 세 패키지와 원장은 그대로 둔다.

[실행 연결 r0002](L1_VIEWER_WORK_RUN_EVIDENCE_HANDOFF_r0002_20261229_KST.md)를 대체한다. [새 Work 화면 연결 인계 r0001](L1_VIEWER_075_WORK_SCREEN_CONNECTION_HANDOFF_r0001_20261229_KST.md)의 별도 설치, 주소 보호, 복귀 절차는 유지한다. 기존 §4.3과 r0002의 코드 대신 아래 §4 **한 파일**을 사용한다. [공통 화면·Linux 분리 설계 r0003](L1_VIEWER_COMMON_LINUX_MODULE_DESIGN_r0003_20261228_KST.md)는 별도 문서다.

## 1. 업무 GPT에 한 번 전달할 요청

```text
저장소 wonhwipark/L1Work · 브랜치 main
handoffs/L1_VIEWER_WORK_RUN_EVIDENCE_HANDOFF_r0003_20261229_KST.md
Work L1-WORKSPACE-RAG-20261111-001. 이번 순차 진행 지시의 범위는 새 Work 격리 시험과 결과 회수까지다.
09·13행 조사와 완료한 시험을 반복하지 않는다. 동일 입력의 기존 결과·영수증부터 확인한다.
업무 GPT는 이 문서를 기준으로 Linux 담당자에게 시험 요청 한 건을 전달하고 결과를 판정한다.
Linux 담당자는 §3의 한 조합과 승인된 읽기 전용 사본으로 §4를 별도 주소에만 연결하고 §5를 수행한다.
중복 실행 또는 기존 결과 불확실 시 재실행하지 않는다. 공식 스킬·원장·운영 서비스·메모·예약·권한을 바꾸지 않는다.
메뉴 전환은 제외한다. 결과와 복귀 근거는 현장 시험 기록에 남기고 §6의 10·14행만 회신한다.
```

문서 열람만으로 별도 실행 권한이 생기지 않는다. 기존 사용자 지시와 허용된 실행 환경을 기준으로 판단한다. 이 문서를 읽은 업무 GPT가 직접 Linux에 접속한다고 가정하지 않는다.

## 2. 조사 결과와 수정 판정

- 09행에서 별도 환경·요청별 인증·별도 주소·개별 권한 확인은 가능했고, 실행 ID의 출처를 찾지 못했다.
- **13행 회신 검산 PASS.** 현장 보고에 따르면 Work 레코드에서만 실행을 찾고 정수 개정만 허용하던 두 제한은 Linux 연결부에 있다. 서비스 계정은 실행 기록과 이력을 읽을 수 있고, 근거·이벤트별 열람 권한을 확인할 수 있다. 현재 실행 파일이 없는 Work도 있으며 연결부만 수정할 수 있다. 호스트 시험 성적은 아직 없다.
- Workflow의 `analysis_runs`와 `read_run`, Kernel의 `viewer_reader().load_record` 및 `work_read_revision`, Viewer의 기존 읽기 경로를 재사용한다. `resolve_viewer_run`은 아래 연결부 내부 함수다. 공식 API 신설이나 데이터 이행은 이번 범위에서 제외한다.

| 검토 항목 | r0003에서 적용한 동작 |
|---|---|
| P1 · 숨긴 근거의 실행 ID | 기록이 없고 근거에서만 실행을 유추할 때, 개별 권한·공개 가능성·개정·확정 상태를 먼저 확인한다. 근거가 전부 제외되면 실행 ID 없이 상세를 닫는다. |
| P1 · 사본 누락 | 실행 폴더가 없거나 자료가 불완전하면 조회를 중단한다. 원본 대조로 현재와 이력이 모두 없다고 확인한 업무만 예외로 연다. |
| P1 · 같은 실행의 상충 기록 | 현재와 이력의 실행 ID가 같으면 전체 JSON 값이 같은 경우에만 하나로 합친다. 충돌·손상·예약값 오용 시 해당 업무를 닫는다. |
| P1 · 권한 회수 | 반환 전 기존 사용자의 권한을 다시 확인한다. 401·403은 그대로 종료한다. 권한이 유지된 자료 변경에만 새 조회를 한 번 허용하고 다시 바뀌면 409로 끝낸다. |
| P2 · 중복 근거 | 서로 다른 두 실행이 같은 근거를 가리키면 근거 자체에 실행 ID가 있어도 제외한다. 선택한 실행의 목록과 명시한 소속이 다를 때도 제외한다. |
| P2 · 부분 분석 | `EVIDENCE_PARTIAL`은 “현재 판단”에 안내를 붙이고 상세를 `partial`로 반환한다. |

### 화면에 표시할 기준

1. 현재 화면은 서버가 확인한 **현재 실행**을 우선한다. 대기·진행·실패·시간 초과 상태도 유지한다. 채택 여부와 최근 성공 시각을 실행 선택에 쓰지 않는다. 과거 실행 지정은 신뢰된 서버에서 소속과 권한을 확인한 경우에만 허용할 수 있다. 이 예시는 브라우저에 선택 기능을 열지 않는다.
2. 현재 파일 없이 이력만 남거나 여러 실행 키가 남으면 `unbound`로 닫는다. 현재와 이력 모두 없을 때 허용된 근거에서 유일한 실행을 확인하면 출처와 상태 미확인을 알린다. 실행 키도 없으면 `NO_ANALYSIS_RUN` 표시와 근거 0건, 일부 조회, 권한이 있는 시도·진행 이력을 제공한다. 표시값을 저장하거나 실제 실행 ID로 쓰지 않는다.
3. Kernel의 정수 0과 `read-…` 문자열을 원형 그대로 사용한다. 개정이 명시된 근거는 자료형과 값이 모두 같아야 한다. 개정이 없는 근거는 실행 소속과 공개 조건으로 판단한다. 실행 키가 없다면 단일 실행의 `evidence_ids`로만 귀속시킨다. 읽기 digest는 쓰기 승인에 쓰지 않는다.
4. 분석 근거는 `HUMAN_CONFIRMED`, 설계 일치, 출처·무결성·권한 확인을 요구한다. 시도 표는 실행을 넘나들므로 각 시도의 원본 ID를 별도로 확인한다. 같은 업무의 이벤트도 ID마다 검사한다. 실행 키가 없는 이벤트는 업무 단위로 처리하고, 제외된 근거를 참조하는 이벤트는 상세 이력에서 뺀다.

## 3. 시험 담당자 준비 사항

### 3.1 고정 조합 하나 선택

이미 준비한 조합이 있으면 유지한다. 새로 준비할 때는 B를 권장한다. 두 조합을 섞거나 운영 패키지를 낮추지 않는다. 아래 해시는 압축 파일의 실제 바이트 기준이다.

| 구분 | Viewer | Workflow | Kernel |
|---|---|---|---|
| A | [0.7.5](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261229-viewer-075) | [1.6.84](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261229-workflow-1684) | 0.7.52 |
| B | [0.7.6](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261229-evidence-check-workflow-1685) | 1.6.85 | 0.7.52 |

<details>
<summary>공식 ZIP 5개와 SHA-256</summary>

```text
b590515d3d4aaab544aa3872f8360616518b3bb785b1611dd8be79a741bcd7d8  l1-workspace-viewer_v0_7_5_1229.zip
2884002f640e2528d2dd7e3c85e52bcfaa94b011760e70ae04c74178dfbb3bce  l1-fix-workflow_v1_6_84_1229.zip
c8c8f795af7f528082b2cb5dacc4f9d3353fcd45ae5925f0b2233079b07bfc79  l1-workspace-viewer_v0_7_6_1229.zip
e9c5b27a54e858c2f38ecadba06c1ffbd77cc07420bfaf9cc14c8e2ca73719b8  l1-fix-workflow_v1_6_85_1229.zip
c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a  work-ledger-kernel_v0_7_52_1229.zip
```

</details>

[연결 인계 §3](L1_VIEWER_075_WORK_SCREEN_CONNECTION_HANDOFF_r0001_20261229_KST.md)의 별도 폴더와 Python 환경을 사용한다. B를 선택했다면 해당 절의 파일명·경로·버전·해시를 표의 B 값으로 바꾼다. 설치 결과 `STAGED`, `active: UNCHANGED`와 실제 서비스 계정의 `preflight.py` 결과 `status=PASS`, `checks.combination.loaded` 두 버전을 확인한다. 예시의 버전 확인은 이 시험 범위에 한정한다.

### 3.2 원본 누락과 실제 실행 없음 구분

1. 기존 서비스의 화면·연결부·기동 방법과 메모 보호 상태를 복귀 기준으로 기록한다. 승인된 업무 한 건과 해당 실행 파일·이력을 같은 시점의 **별도 읽기 전용 사본**으로 준비한다. 기존 운영 폴더 전체와 메모 저장소를 연결하지 않는다. 변경·손상·복수 사용자 사례는 가상 자료를 사용한다.
2. 시험 전 원본과 사본의 해당 Work, 현재 실행 파일, 이력 파일 목록·크기·해시를 대조한다. 서비스 계정에서 실행 폴더와 이력이 실제로 읽히고, 원장과 같은 루트이며, 파일이나 상위 폴더에 링크가 없는지 확인한다. 사본에서만 빠진 파일, 읽기 실패, 원본 변경, 잘못된 루트라면 시험을 중지한다. 빈 폴더를 만들어 통과시키지 않는다.
3. 원본과 사본에서 현재·이력이 **모두 없음**을 확인한 업무 ID만 서버 메모리의 `verified_empty`에 넣는다. 초기값은 빈 집합이다. 13행 d의 답이나 사본만으로 등록하지 않는다. 사본 교체 시 다시 대조한다. 이 목록은 외부 요청에서 받지 않는다.
4. 기존 로그인 정책으로 허용된 Work와 표시 필드를 제한한다. `work_ids`에는 해당 사용자가 제목·상태·현재 실행 식별 정보·진행 요약을 볼 수 있는 업무만 넣는다. 개별 근거·이벤트·시도 원본은 `can_read`에서 출처·무결성과 열람 가능 여부를 각각 확인한다. 판단할 수 없으면 거부한다. 승인되지 않은 필드는 허용 목록에서 뺀다.

### 3.3 연결 방법

- §4의 Python 블록 한 개를 새 시험 폴더에 `viewer_run_link.py`로 저장한다. 예전 파일을 덮어쓰지 않는다. UTF-8, BOM 없음, LF, 마지막 줄바꿈 한 개 기준 **13,299 bytes** 및 SHA-256 `65af05a6e7e525ee5e773ee9ab7d2bc2552547ac31eb2766809f2fdf956e7dbf`를 대조한다.
- 기존 서버의 `policy.user(environ)`, `scope(user)`, `work_ids(user)`, `can_read(user, work_id, source_id)`, `show_attempts`를 연결한다. 로그인·계정·권한이 바뀌면 scope를 교체한다. 기존 정책에서 매번 재확인하며 고정 사용자나 일괄 허용을 쓰지 않는다. 비교표 시험에는 `show_attempts=True`가 필요하다.
- `kernel`은 **먼저 존재와 권한을 확인한** 시험 원장 사본으로 만든다. `html_file`은 실제 로드된 Viewer의 `releases/<버전>/dist/work/index.html`이다. 서버에 `viewer_run_link.make_app(kernel, policy, html_file, verified_empty=verified_empty)`를 연결한다. 기존 §4.3의 `make_app`을 중첩하지 않는다.
- 별도 시험 주소 `/work-test/`와 두 GET 경로만 허용한다. 기존 서버가 인증, 접근 대상, 쿼리 로그 제외, 로그아웃 시 `window.L1Workspace.clear()` 호출을 맡는다. 소스·원장·설정 파일을 웹에 노출하지 않는다. 메인 HTML, Today 경로, 공용 설치본과 서버 정책을 바꾸지 않는다.

## 4. 연결부 참고 구현

<details>
<summary>viewer_run_link.py 전체 코드 · 시험용 WSGI 앱</summary>

```python
"""격리 시험용 Linux 연결부. 공식 패키지 밖에 두며 쓰기·기동 기능은 없다."""
import hashlib
import json
import re
import stat
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import parse_qs

import attempt_read
import boundary
import preflight
from viewer_read import _id, _public
from l1_fix_workflow.analysis_execution import read_run

WORK = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
NONE = "NO_ANALYSIS_RUN"
TEXT = {
    "QUEUED": "분석 대기 중입니다.", "RUNNING": "분석 진행 중입니다.",
    "FAILED": "최근 분석 실행이 실패했습니다.", "FLA_FAILED": "최근 로그 분석이 실패했습니다.",
    "TIMED_OUT": "최근 분석 실행이 시간 초과됐습니다.", "STALE": "최근 분석이 응답하지 않습니다.",
    "PREFLIGHT_BLOCKED": "로그 분석 전 검사에서 실행이 중단됐습니다.",
    "FLA_REVIEW_REQUIRED": "로그 분석 결과가 검토를 기다립니다.",
    "EVIDENCE_PARTIAL": "분석 근거가 일부만 확보됐습니다. 완료 판단을 보류하세요.",
    "FOLLOWUP_RECORDED": "추가 분석이 기록됐습니다. 확정 여부를 확인하세요.",
    "SUCCEEDED": "분석 실행이 끝났습니다. 최종안 채택 여부는 별도로 확인하세요.",
}
HEADERS = (("Content-Type", "application/json; charset=utf-8"),
           ("Cache-Control", "private, no-store, max-age=0"),
           ("Vary", "Cookie, Authorization"), ("X-Content-Type-Options", "nosniff"))


class Changed(Exception):
    pass


def _check(ok):
    if not ok:
        raise ValueError("inconsistent input")


def _exists(path, is_dir=False):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return False
    _check(stat.S_ISDIR(mode) if is_dir else stat.S_ISREG(mode))
    return True


def _unique(pairs):
    data = dict(pairs)
    _check(len(data) == len(pairs))
    return data


def _run(path, wid):
    _check(_exists(path))
    r = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    _check(isinstance(r, dict) and r.get("work_id") == wid and r.get("state") in TEXT)
    _check(_id(r.get("run_id")) and r["run_id"] != NONE)
    ids = r.get("evidence_ids", [])
    _check(isinstance(ids, list) and all(map(_id, ids)) and len(ids) == len(set(ids)))
    return r


def _records(root, wid):
    base = root / "analysis_runs"
    _check(_exists(base, True))
    path = base / (wid + ".json")
    now = _run(path, wid) if _exists(path) else None
    past = base / "history"
    runs = {}
    if _exists(past, True) and _exists(past / wid, True):
        for p in (past / wid).iterdir():
            if p.suffix != ".json":
                continue
            row = _run(p, wid)
            _check(p.stem == row["run_id"] and p.stem not in runs)
            runs[p.stem] = row
    if now is not None:
        name = now["run_id"]
        if name in runs:
            _check(json.dumps(runs[name], sort_keys=True) == json.dumps(now, sort_keys=True))
        runs[name] = now
        # 공식 조회가 시간 초과를 STALE로 계산하는 경우만 상태 차이를 허용한다.
        live = read_run(root, wid)
        expected = dict(now)
        if now["state"] in ("QUEUED", "RUNNING") and live.get("state") == "STALE":
            expected.update(state="STALE", reason=live.get("reason"))
        if live != expected:
            raise Changed()
        now = live
    return now, runs


def _same(row, wid, rev):
    return _public(row) and all(
        d.get("work_id", wid) == wid and type(d.get("revision", rev)) is type(rev)
        and d.get("revision", rev) == rev for d in (row, row.get("metadata") or {}))


def resolve_viewer_run(kernel, wid, can_read, verified_empty, selected_run_id=None):
    """서버 전용. verified_empty는 원본과 사본 모두 현재·이력이 없다고 확인한 Work 집합."""
    _check(WORK.fullmatch(wid))
    record = kernel.viewer_reader().load_record(wid)
    rev = record["revision"]
    _check((type(rev) is int and rev >= 0) or _id(rev))
    if not _public(record):
        raise PermissionError
    now, runs = _records(kernel.storage.root, wid)
    if not now and not runs:
        _check(wid in verified_empty)
    owners = defaultdict(set)
    for rid, row in runs.items():
        for eid in row.get("evidence_ids", []):
            owners[eid].add(rid)
    diag = kernel.work_resume(wid, "diagnostic", journal_limit=2000)
    stale = {x["id"] for x in diag["lifecycle"]["stale_evidence"]}
    rows = record["evidence_index"]
    counts = Counter(x["id"] for x in rows)
    _check(all(_id(i) and n == 1 for i, n in counts.items()))
    superseded = {x.get("supersedes") for x in rows if x.get("confidence_state") == "HUMAN_CONFIRMED"}
    keys, visible, excluded, conflict = set(), defaultdict(set), set(), set()
    for row in rows:
        key, eid = row.get("run_id"), row["id"]
        if key is not None:
            _check(_id(key) and key != NONE)
            keys.add(key)
        links = owners.get(eid, set())
        if len(links) > 1 or (key and links and key not in links):
            conflict.add(eid)
            excluded.update(links)
            if key:
                excluded.add(key)
            continue
        owner = key or next(iter(links), None)
        if not owner:
            continue
        good = (_same(row, wid, rev) and row.get("confidence_state") == "HUMAN_CONFIRMED"
                and eid not in stale and eid not in superseded and not row.get("stale")
                and not row.get("invalidated") and row.get("evidence_id", eid) == eid
                and (not record.get("spec_digest") or row.get("spec_digest") == record["spec_digest"])
                and can_read(eid))
        if good:
            visible[owner].add(eid)
        else:
            excluded.add(owner)

    # 후보를 특정할 수 없으면 실행 ID를 응답에 싣지 않는다.
    if selected_run_id is not None:
        if selected_run_id not in runs and not (not runs and visible.get(selected_run_id)):
            return {"status": "NOT_FOUND"}
        rid = selected_run_id
    elif now:
        rid = now["run_id"]
    elif runs or len(keys) > 1:
        return {"status": "AMBIGUOUS"}
    elif keys:
        if not visible:
            return {"status": "UNBOUND"}
        rid = next(iter(visible))
    else:
        rid = NONE

    source = now if now and now["run_id"] == rid else runs.get(rid)
    state = source["state"] if source else None
    ids = visible.get(rid, set())
    listed = set((source or {}).get("evidence_ids", []))
    complete = bool(source and rid not in excluded and listed <= ids
                    and state != "EVIDENCE_PARTIAL")
    events = []
    for event in diag["context_events"]:
        md = event.get("metadata") or {}
        tags = {d[k] for d in (event, md) for k in ("run_id", "source_run_id") if k in d}
        if tags and (rid == NONE or tags != {rid}):
            continue
        refs = {d["evidence_id"] for d in (event, md) if "evidence_id" in d}
        eid = event["event_id"]
        if _id(eid) and _same(event, wid, rev) and refs <= ids and can_read(eid):
            events.append(eid)
        else:
            complete = False
    note = TEXT.get(state, "외부 근거에서 확인한 실행입니다. 실행 상태는 미확인입니다.")
    if rid == NONE:
        note = "분석 실행 기록이 없습니다. 허용된 시도와 진행 이력을 표시합니다."
    return dict(status="NO_RUN" if rid == NONE else "SELECTED", run_id=rid, state=state,
                revision=rev, revision_source=record["revision_source"], read_digest=record["read_digest"],
                evidence_ids=sorted(ids), event_ids=sorted(events), complete=complete,
                analysis=note, conflicts=conflict,
                run_digest=hashlib.sha256(json.dumps(runs, sort_keys=True).encode()).hexdigest())


def _reply(code, status):
    return code, HEADERS, json.dumps({"status": status}).encode()


def _detail(mount, kernel, policy, user, wid, scope, query, inventory, verified_empty):
    def authorized():
        g = inventory()
        if g["scope"] != scope or wid not in g["work_ids"]:
            raise PermissionError

    def allowed(key):
        return policy.can_read(user, wid, key) is True

    def snapshot():
        authorized()
        item = resolve_viewer_run(kernel, wid, allowed, verified_empty)
        if item["status"] not in ("SELECTED", "NO_RUN"):
            return item, None
        g = {k: item[k] for k in ("revision", "run_id", "complete", "evidence_ids", "event_ids", "analysis")}
        g.update(allowed=True, scope=scope, work_id=wid,
                 fields=["title", "stage", "next", "blocker", "finding", "event_text", "analysis"])
        if policy.show_attempts is True:
            sources = attempt_read.source_ids(kernel, wid)
            g["attempt_sources"] = [s for s in sources if s not in item["conflicts"] and allowed(s)]
            g["fields"].append("attempts")
        return item, g

    for _ in range(2):
        authorized()
        grant = None

        def check_access(requested):
            authorized()
            if requested != wid or grant is None:
                raise PermissionError
            if "attempts" in grant["fields"] and policy.show_attempts is not True:
                raise PermissionError
            for key in ("evidence_ids", "event_ids", "attempt_sources"):
                if not all(allowed(i) for i in grant.get(key, ())):
                    raise PermissionError
            return grant

        try:
            found, grant = snapshot()
            if grant is None:
                authorized()
                return _reply(200, "unbound")
            response = mount.read(inventory, check_access, method="GET",
                                  resource="detail", query_string=query)
            if response[0] in (401, 403):
                return response
            check_access(wid)
            after = snapshot()
            check_access(wid)
            if after == (found, grant):
                return response
        except Changed:
            if grant is not None:
                check_access(wid)
            else:
                authorized()
        except Exception:
            if grant is not None:
                check_access(wid)
            else:
                authorized()
            raise
    return _reply(409, "mismatch")


def make_app(kernel, policy, html_file, *, verified_empty=(), prefix="/work-test/"):
    """호스트는 인증된 별도 시험 주소에만 연결한다."""
    html = Path(html_file).resolve(strict=True)
    release = Path(boundary.__file__).resolve().parents[1]
    pairs = {"0.7.5": ["1.6.84", "0.7.52"], "0.7.6": ["1.6.85", "0.7.52"]}
    _check(html == release / "dist/work/index.html" and release.name in pairs)
    _check(prefix.startswith("/") and prefix.endswith("/") and prefix != "/")
    empty = frozenset(verified_empty)
    page, mount = html.read_bytes(), boundary.IsolatedWork(kernel)

    def handle(env):
        user = policy.user(env)
        if user is None:
            return _reply(401, "denied")
        if env["REQUEST_METHOD"] != "GET":
            code, headers, body = _reply(405, "unavailable")
            return code, headers + (("Allow", "GET"),), body
        path = env.get("PATH_INFO", "")
        if path not in (prefix, prefix + "api/works", prefix + "api/detail"):
            return _reply(404, "unavailable")
        check = preflight.check()
        if not mount.ready or check["status"] != "PASS" or check["checks"]["combination"]["loaded"] != pairs[release.name]:
            return _reply(503, "unsupported")
        if path == prefix:
            return 200, (("Content-Type", "text/html; charset=utf-8"),) + HEADERS[1:], page

        def inventory():
            if policy.user(env) != user:
                raise PermissionError
            return dict(allowed=True, scope=policy.scope(user), complete=True,
                        work_ids=sorted(policy.work_ids(user)), fields=["title", "state", "updated_at"])

        query = env.get("QUERY_STRING", "")
        if path.endswith("/works"):
            return mount.read(inventory, lambda w: {"allowed": False}, method="GET",
                              resource="works", query_string=query)
        if len(query) > 1024:
            return _reply(400, "unavailable")
        try:
            p = parse_qs(query, keep_blank_values=True, max_num_fields=2)
            (wid,), (scope,) = p["work_id"], p["scope"]
        except (ValueError, KeyError):
            return _reply(400, "unavailable")
        if not WORK.fullmatch(wid) or not _id(scope):
            return _reply(400, "unavailable")
        return _detail(mount, kernel, policy, user, wid, scope, query, inventory, empty)

    def app(environ, start_response):
        try:
            code, headers, body = handle(environ)
        except PermissionError:
            code, headers, body = _reply(403, "denied")
        except Exception:
            code, headers, body = _reply(503, "unavailable")
        start_response(f"{code} -", [*headers, ("Content-Length", str(len(body)))])
        return [body]
    return app
```

</details>

## 5. 수락 시험과 복귀

현장에서는 아래 순서로 확인한다. 호스트의 기존 결과가 같은 입력에 대해 유효하면 재사용한다. 반복해서 실패한 분석을 다시 실행하거나 확정되지 않은 근거를 승격하지 않는다.

| 회신 위치 | 시험 | 통과 기준 |
|---|---|---|
| 10a | 설치·사전 검사 | §3의 한 조합, 경로 분리, 쓰기 금지, 시행 전 기준과 실제 로드 버전 확인 |
| 10b | 목록과 상세 | 허용한 업무 검색 → 상세 → 뒤로 가기. 검색어와 위치 복원, 동일 업무의 원장 요약과 대조 |
| 10c | 30초 사용성 | 실제 사용자가 시도 3회 이상인 승인 업무를 처음 연 뒤 30초 안에 최종안 또는 미채택, 앞선 실패 이유, 남은 일을 답한다. README 첫 화면과 일치한다. 화면 자동 시험으로 대신하지 않는다. |
| 10d | 권한·쓰기 보호 | 계정 두 개로 목록 분리, 직접 접근과 권한 회수 403, 로그아웃 401 및 화면 지움, POST 405, 시도 원본 하나 제외 시 해당 시도 숨김 |
| 14a | 개정 | 정수 0과 실제 Kernel의 digest 모두 상세와 확정 근거 표시. 값 또는 자료형이 다른 근거 제외 |
| 14b | 근거·손상 | 타 실행, 중복 소속, 권한 없는 근거와 해당 근거에서만 얻은 ID가 응답에 없다. 동일 실행 ID의 기록이 충돌하거나 파일이 손상되면 닫힌다. |
| 14c | 실행 선택 | 이전 성공 후 현재 실패, 부분 분석 안내, 실행이 없는 업무의 일부 조회와 비교표, 외부 근거의 유일한 실행을 구분한다. 이력만 존재하거나 후보가 여러 개면 닫는다. 폴더 누락·부재 미확인도 닫는다. |
| 14d | 조회 중 변경 | 가상 자료로 실행 교체 1회 시 새 결과만, 계속 교체 시 409, 권한 회수와 동시 교체 시 403을 확인한다. 거부 뒤 대체 응답을 반환하지 않는다. |
| 14e | 보존 | 읽기 전용 시험 사본의 원장·실행 기록, 공식 설치 파일, 기존 메인 화면의 전후 해시 동일. 기존 메뉴와 Today 메모 경로·동작 유지. 변경을 모의한 가상 자료는 보존 대조에서 분리한다. |
| 10e | 시험 주소 복귀 | 시험 연결을 끊어 404와 기존 주소 정상 동작을 확인하고 다시 연결해 상세 확인. 시험 종료 시 시험 연결만 해제하고 원래 경로를 유지한다. |

**중단 조건**　다른 사용자·다른 실행 자료가 보이거나 쓰기·메모 변경·복귀 실패를 발견하면 즉시 시험 주소를 분리한다. 승인 범위와 격리가 불분명하면 해당 단계는 미실행이다. 해당 시험의 근거를 보존하고 운영 원장, 기존 서비스와 공식 패키지를 손대지 않는다.

**해석 주의**　설계 등록 이전의 근거는 현재 설계와 일치하지 않아 제외될 수 있다. 로그 분석으로 덮어써진 과거 기록은 복원하거나 추정하지 않는다. 일반적인 시험 결과는 시도 비교표에 있을 수 있다. 원인 분석 근거가 0건이라고 해서 자동으로 누락 오류로 판정하지 않는다.

## 6. 숫자 두 줄 회신

기존 [연결 인계 §6](L1_VIEWER_075_WORK_SCREEN_CONNECTION_HANDOFF_r0001_20261229_KST.md)의 10행과 [실행 연결 r0002 §7](L1_VIEWER_WORK_RUN_EVIDENCE_HANDOFF_r0002_20261229_KST.md)의 14행을 유지한다. 09·11·12·13행은 다시 보내지 않는다.

| 행 | a | b | c | d | e | 모두 미확인 | 모두 통과 |
|---|---|---|---|---|---|---|---|
| 10 | 설치 | 목록·상세 | 비교표·30초 | 권한·쓰기 | 시험 주소 복귀 | `10 00000 05` | `10 11111 09` |
| 14 | 개정 | 근거·손상 | 선택·부재 | 변경·권한 | 보존 | `14 00000 07` | `14 11111 00` |

위 숫자는 검산 예시다. 형식은 `행번호 abcde 검산`이며 검산은 `(6 × 행번호 + a + 2b + 3c + 4d + 5e) % 11`을 두 자리로 표시한다. 1은 모두 통과, 2는 하나 이상 실패, 0은 미확인 또는 미실행이다. 비교표를 끄고 시험한 경우에만 10c에 3을 쓸 수 있으며 최종 목표 달성으로 세지 않는다.

업무 환경의 기존 시험 기록에 입력 revision·실제 버전, 항목별 PASS / FAIL / SKIP / NOT_RUN, 30초 확인 결과, 전후 해시, 제외 사유, 복귀 결과, 증거·영수증 위치와 다음 행동을 남긴다. 전달 회신에는 업무·실행·근거 ID, 사용자명, 경로, 로그, 원문과 메모를 넣지 않는다.

**운영 전환은 별도 판정이다.** 두 행 모두 통과한 뒤에도 [분리 설계 §5.2·5.3](L1_VIEWER_COMMON_LINUX_MODULE_DESIGN_r0003_20261228_KST.md)의 메모 저장·재조회 경로와 공유 경로 영향 확인, 기준본 → 후보 → 기준본 복귀 연습, 별도 전환 승인이 필요하다. 10e의 시험 주소 분리와 이 복귀 연습은 각각 기록한다. 승인되면 기존 주소의 Work 메뉴만 전환하고 실제 화면을 확인한다. 실패하면 기존 Work로 되돌린다. Today 내부 링크와 Knowledge는 유지한다.

## 7. 개발 검증과 미확인 범위

- **PASS · 합성 회귀시험**　§4 파일과 공식 패키지 2개 조합으로 각 71개 검사, 합계 142개를 통과했다. 같은 71개 항목을 두 조합에 적용했다. 로컬 HTTP 목록·상세, 채택안과 세 시도의 응답 내용, 접근 거부·재조회, 6개 검토 사항, 시험 주소 분리·재연결, 읽기 전용 사본 파일 해시 불변을 확인했다. 기존 시도 비교표 시험도 양쪽에서 통과했다.
- **입력**　[Viewer 0.7.5](https://github.com/wonhwipark/L1Work/commit/9020d9b8e1d410bf99b2847f8b93cde51799aced), [Workflow 1.6.84와 Kernel 0.7.52](https://github.com/wonhwipark/L1Work/commit/ce43dd435c520bdafde513b73eac2ffd73d93d5b), [Viewer 0.7.6과 Workflow 1.6.85](https://github.com/wonhwipark/L1Work/commit/cff9d67db0ceb375c29dadb668e7e2caec9dd9d1)의 배포 입력 ZIP 5개를 §3 해시와 대조했다. [기존 합성 자료와 시도 시험](https://github.com/wonhwipark/L1Work/blob/cff9d67db0ceb375c29dadb668e7e2caec9dd9d1/release-request/review/attempt_check.py)을 시험 환경에서 재사용했다.
- **NOT_RUN**　브라우저 화면 판정은 시험 주소 연결 실패로 수행하지 못했다. 실제 Linux 연결부 반영, 현장 인증·사용자 자료, 30초 확인, 10·14행 수락, 독립 리뷰, 운영 복귀 연습 및 메뉴 전환도 미실행이다. 이 기록은 현장 시험 결과를 대신하지 않는다.
