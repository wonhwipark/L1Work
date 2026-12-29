# Work 상세의 실행 조회·선택·근거 연결 계약 · Linux 연결부 적용 인계

**r0002 · 2026-12-29 KST · L1-WORKSPACE-RAG-20261111-001 · 업무 GPT 및 Linux 실행 담당자용**

**목표**　Work 상세가 열리고, 화면의 근거가 어느 분석 실행에서 나왔는지 틀리지 않게 한다. 공식 Viewer·Workflow·Kernel과 원장은 바꾸지 않고 **Linux 연결부만** 고친다.

이 문서는 [r0001](L1_VIEWER_WORK_RUN_EVIDENCE_HANDOFF_r0001_20261229_KST.md)을 대체한다. r0001의 11·12행은 쓰지 않는다. 설치·주소 연결·복귀 절차는 [새 Work 화면 연결 인계 r0001](L1_VIEWER_075_WORK_SCREEN_CONNECTION_HANDOFF_r0001_20261229_KST.md)을 그대로 따른다. 이 문서 게시는 설치·시험·운영 전환 승인이 아니다.

## 1. 업무 GPT에 전달할 요청

```text
저장소 wonhwipark/L1Work · 브랜치 main
handoffs/L1_VIEWER_WORK_RUN_EVIDENCE_HANDOFF_r0002_20261229_KST.md
기존 09행과 추가 조사 결과를 재사용하고 §2의 다섯 항목만 읽기 전용으로 대조한다.
업무 본문·메모를 열지 말고 설치·수정·기동·재실행 없이 §7의 13행 한 줄만 회신한다.
사용자가 "격리 시험 진행"이라고 승인한 경우에만 별도 시험 환경의 Linux 연결부에
§4를 적용하고 §5를 시험한 뒤, 기존 연결 인계의 10행과 이 문서의 14행을 회신한다.
공식 스킬이나 원장을 바꿔야 하면 멈추고 해당 자리에 2를 적는다. 운영 전환은 하지 않는다.
```

## 2. 원인 판단과 먼저 확인할 것

| 보고된 내용 | 공개 코드 대조 | 판단 |
|---|---|---|
| Workflow는 실행 ID를 `analysis_runs`에 저장한다 | 맞음 | 이 기록을 실행 ID의 출처로 쓴다 |
| Viewer가 Work 레코드에서만 실행 ID를 찾는다 | 공식 Viewer 0.7.0~0.7.3, 0.7.5, 0.7.6은 찾지 않는다. 서버가 넘긴 `run_id`를 쓴다 | Linux 연결부의 동작으로 추정 |
| 정수 개정만 근거를 허용한다 | 같은 버전들은 0 이상의 정수와 `read-…` 문자열을 모두 받는다 | Linux 연결부의 검사로 추정 |

사내 코드는 보지 못했으므로 뒤의 두 줄은 추정이다. 13행에서 확인한다.

| 자리 | 확인할 것 | 1 | 2 |
|---|---|---|---|
| a | 위 두 제한이 Linux 연결부에 있는가 | 연결부에 있음 | 공식 파일 또는 그 수정본에 있음 |
| b | 서비스 계정이 원장과 같은 루트의 `analysis_runs`와 그 아래 `history`를 읽을 수 있는가 | 가능 | 불가 |
| c | 근거·이벤트 ID 하나하나의 열람 권한을 요청마다 확인할 수 있는가 | 가능 | 불가 |
| d | `analysis_runs/<업무 ID>.json`이 없는 업무가 있는가. 파일 이름만 세고 본문은 열지 않는다 | 없음 | 있음 |
| e | 공식 스킬·원장 변경 없이 §4 코드를 연결부에 넣을 수 있는가 | 가능 | 불가 |

d의 2는 실패가 아니다. §3.2의 4번이 실제로 필요하다는 뜻이다. 건수는 업무 환경에만 기록한다.

## 3. 계약

### 3.1 실행 조회 함수

`resolve_viewer_run(root, kernel, work_id, selected_run_id=None)`은 **서버 내부 함수**다. 공식 패키지에는 없으며 §4 코드로 추가한다. 브라우저용 주소나 원장 파일 경로는 새로 공개하지 않는다.

| 반환값 | 뜻 |
|---|---|
| `status` | `SELECTED` 선택됨 · `NO_RUN` 실행 기록 없음 · `AMBIGUOUS` 특정 불가 · `NOT_FOUND` 지정한 실행 없음 · `UNAVAILABLE` 손상·충돌 |
| `run_id`, `state`, `reason` | 선택한 실행, 실행 상태, 선택 이유. `reason`은 서버 안에서만 쓴다 |
| `revision`, `revision_source`, `read_digest` | Kernel이 준 값과 자료형 그대로 |
| `evidence_ids`, `complete` | 그 실행에 속하고 표시 조건을 갖춘 근거. 하나라도 제외했으면 `complete=False` |

이 함수는 권한을 판단하지 않는다. 업무 열람 권한은 호출 전에, ID별 권한은 `build_grant`에서 기존 서버 정책으로 확인한다. 기존 `read_run`은 파일 없음과 일부 손상을 똑같이 `NOT_STARTED`로 돌려주므로 단독으로 쓰지 않는다.

### 3.2 실행이 여러 개일 때

위에서부터 처음 해당하는 것 하나만 쓴다.

1. **사용자가 지정한 실행.** 없는 ID이면 다른 실행으로 대신하지 않는다. 현재 화면에는 선택 기능이 없으므로 평소에는 건너뛴다.
2. **`analysis_runs`의 현재 실행.** 실패·대기·진행 중이어도 이 실행을 쓰고, 상태를 화면의 “현재 판단”에 문장으로 보여 준다. 이전 성공 근거를 섞지 않는다.
3. **근거에 적힌 유일한 실행.** 실행 기록이 전혀 없고 근거의 실행 ID가 하나뿐일 때만 쓴다. 외부 분석 보고서만 등록한 업무가 여기에 해당한다.
4. **실행 없음.** 실행 기록도, 근거의 실행 ID도 없으면 `NO_ANALYSIS_RUN`으로 상세를 연다.
5. **그 밖에는 열지 않는다.** 현재 기록 없이 이력만 남았거나 후보가 둘 이상이면 기존 `unbound` 안내를 쓴다. 파일 시각, 이름 순서, 최근 성공으로 고르지 않는다.

**`NO_ANALYSIS_RUN` 예외**　2026-12-29 사용자가 게시를 승인한 기준이다. 이 값은 실행 ID가 아니라 “분석 실행 없음” 표시다. 분석 근거는 0건으로 두고 일부 조회로 표시하며, 시도 비교표와 진행 이력만 권한에 따라 보여 준다. 이 값을 원장이나 근거에 저장하지 않는다. 다른 임의 ID는 계속 금지한다.

채택된 시도는 실행 선택에 쓰지 않는다. 채택 기록에는 분석 실행 ID가 없다. 채택 여부는 기존 시도 비교표가 따로 보여 준다.

### 3.3 개정과 근거 연결

**개정은 “조회 중 업무가 바뀌었는가”만 확인한다. 근거의 소속은 실행 ID로 확인한다.**

| 대상 | 규칙 |
|---|---|
| Work 개정 | Kernel이 준 값과 자료형을 그대로 비교한다. 정수 0도 유효하다. `read-…`를 정수로 바꾸거나 자르지 않는다. 쓰기 승인에 쓰지 않는다 |
| 근거에 개정이 없음 | 정상이다. 현재 Kernel의 근거 형식에는 개정 항목이 없다. 제외 사유로 쓰지 않는다 |
| 근거에 개정이 있음 | 과거·외부 자료일 수 있다. 자료형과 값이 모두 같을 때만 허용한다 |
| 근거에 실행 ID가 있음 | 선택한 실행과 같아야 한다. 실행 기록의 목록에 있어도 ID가 다르면 제외한다 |
| 근거에 실행 ID가 없음 | 선택한 실행 기록의 `evidence_ids`에 있고 다른 실행 기록과 겹치지 않을 때만 연결한다 |
| 표시 조건 | `HUMAN_CONFIRMED`, 현재 설계와 일치, 개별 열람 권한. 만료·대체 여부는 기존 Viewer가 다시 거른다 |
| 이벤트 | 보통 실행 ID가 없다. 없으면 업무 단위 기록으로 보고 ID별 권한만 확인한다. 있으면 선택한 실행과 같아야 한다 |

조회 전후의 실행·개정·근거 목록이 다르면 한 번만 다시 읽는다. 또 바뀌면 409로 닫는다. 권한 회수는 다시 읽어도 403이다.

## 4. Linux 연결부에 넣을 코드

### 4.1 `viewer_run_link.py`

파일을 쓰지 않으며 새 서버나 의존성이 없다. 공식 패키지 폴더가 아니라 Linux 연결부 쪽에 둔다.

```python
"""Linux Viewer 연결부 참고 구현 (r0002, 운영 미적용).

공식 Viewer·Workflow·Kernel과 원장은 바꾸지 않는다. 파일을 쓰지 않는다.
로그인, 업무 권한, ID별 열람 권한(can_read)은 기존 서버가 판단해 넘긴다.
"""
import json
import re

from l1_fix_workflow.analysis_execution import read_run

SAFE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
NO_RUN = "NO_ANALYSIS_RUN"   # 실행 ID가 아니라 "분석 실행 없음" 표시
OPENABLE = ("SELECTED", "NO_RUN")
STATE_TEXT = {
    "QUEUED": "분석 대기 중입니다.", "RUNNING": "분석 진행 중입니다.",
    "FAILED": "최근 분석 실행이 실패했습니다.", "FLA_FAILED": "최근 로그 분석이 실패했습니다.",
    "TIMED_OUT": "최근 분석 실행이 시간 초과됐습니다.", "STALE": "최근 분석 실행이 응답하지 않습니다.",
    "PREFLIGHT_BLOCKED": "최근 로그 분석이 사전 검사에서 막혔습니다.",
    "FLA_REVIEW_REQUIRED": "로그 분석 결과가 검토를 기다립니다. 아직 확정 근거가 아닙니다.",
}


def _load(path, work_id):
    """파일 없음은 None, 손상·소속 불일치는 예외. read_run은 둘을 구분하지 않는다."""
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get("work_id") != work_id or not isinstance(data.get("state"), str)
            or not isinstance(data.get("run_id"), str) or not SAFE.fullmatch(data["run_id"])):
        raise ValueError("run record mismatch")
    ids = data.get("evidence_ids") or []
    if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("run evidence list invalid")
    return data


def _values(row, *names):
    return [src[n] for src in (row, row.get("metadata") or {}) for n in names if n in src]


def resolve_viewer_run(root, kernel, work_id, *, selected_run_id=None, allow_no_run=True):
    """실행 하나와 그 실행에 속한 근거 ID를 돌려준다. 권한은 판단하지 않는다."""
    out = {"status": "UNAVAILABLE", "reason": "", "work_id": work_id, "run_id": None, "state": None,
           "revision": None, "revision_source": None, "read_digest": None, "evidence_ids": [], "complete": False}
    try:
        if not isinstance(work_id, str) or not SAFE.fullmatch(work_id):
            raise ValueError("unsafe work id")
        record = kernel.viewer_reader().load_record(work_id)      # 근거 하나의 실행 키가 충돌해도 예외
        out.update({k: record[k] for k in ("revision", "revision_source", "read_digest")})
        base = root / "analysis_runs"
        current = _load(base / f"{work_id}.json", work_id)
        folder = base / "history" / work_id
        history = [_load(p, work_id) for p in sorted(folder.glob("*.json"))] if folder.is_dir() else []
        runs = {}
        for item in [*history, *([current] if current else [])]:
            old = runs.get(item["run_id"])
            if old and old is not current and item is not current:
                raise ValueError("duplicate run record")
            runs[item["run_id"]] = item
        keyed = {r["run_id"] for r in record["evidence_index"] if r.get("run_id")}

        if selected_run_id is not None:
            if selected_run_id not in runs and selected_run_id not in keyed:
                return {**out, "status": "NOT_FOUND", "reason": "SELECTED_RUN_UNKNOWN"}
            run, reason = selected_run_id, "USER_SELECTED"
        elif current:
            run, reason = current["run_id"], "CURRENT_RUN"
        elif history or len(keyed) > 1:
            return {**out, "status": "AMBIGUOUS", "reason": "CURRENT_RUN_MISSING"}
        elif keyed:
            run, reason = next(iter(keyed)), "ONLY_RUN_IN_EVIDENCE"
        elif allow_no_run:
            return {**out, "status": "NO_RUN", "reason": "NO_RUN_RECORDED", "run_id": NO_RUN}
        else:
            return {**out, "status": "UNBOUND", "reason": "NO_RUN_RECORDED"}

        chosen = runs.get(run)
        listed = set((chosen or {}).get("evidence_ids") or [])
        others = {i for r, item in runs.items() if r != run for i in item.get("evidence_ids") or []}
        ids, dropped = [], False
        for row in record["evidence_index"]:
            key, eid = row.get("run_id"), row.get("id")
            if not (key == run if key else eid in listed):
                dropped |= eid in listed
                continue
            fits = (not (not key and eid in others)
                    and all(type(v) is type(record["revision"]) and v == record["revision"] for v in _values(row, "revision"))
                    and row.get("confidence_state") == "HUMAN_CONFIRMED"
                    and (not record.get("spec_digest") or row.get("spec_digest") == record["spec_digest"]))
            if fits:
                ids.append(eid)
            else:
                dropped = True
        dropped |= bool(listed - {r.get("id") for r in record["evidence_index"]})
        state = read_run(root, work_id)["state"] if chosen is not None and chosen is current else (chosen or {}).get("state")
        return {**out, "status": "SELECTED", "reason": reason, "run_id": run, "state": state,
                "evidence_ids": sorted(ids), "complete": not dropped}
    except Exception as exc:
        return {**out, "status": "UNAVAILABLE", "reason": type(exc).__name__}


def build_grant(found, kernel, *, scope, can_read, fields, attempt_sources=None):
    """기존 work_access가 돌려줄 값. 업무 열람 권한을 확인한 뒤에만 부른다."""
    work_id = found["work_id"]
    grant = {"allowed": True, "scope": scope, "work_id": work_id, "fields": list(fields),
             "revision": found["revision"], "run_id": found["run_id"], "complete": False,
             "evidence_ids": [], "event_ids": []}
    if found["status"] not in OPENABLE:
        grant["run_id"] = None                                   # Viewer의 기존 unbound 안내
        return grant
    grant["evidence_ids"] = [i for i in found["evidence_ids"] if can_read(i)]
    events = kernel.work_resume(work_id, "diagnostic", journal_limit=2000)["context_events"]
    # 이벤트에는 보통 실행 키가 없다. 키가 없으면 업무 단위 기록으로 보고 ID별 권한만 확인한다.
    mine = [e["event_id"] for e in events if set(_values(e, "run_id", "source_run_id")) <= {found["run_id"]}]
    grant["event_ids"] = [i for i in mine if can_read(i)]
    grant["complete"] = found["complete"] and grant["evidence_ids"] == found["evidence_ids"] and grant["event_ids"] == mine
    note = "분석 실행 기록이 없는 업무입니다. 시도 기록만 표시합니다." if found["status"] == "NO_RUN" else STATE_TEXT.get(found["state"])
    if note:
        grant["analysis"] = note                                 # 기존 화면의 "현재 판단"에 표시
        grant["fields"] = list(dict.fromkeys([*grant["fields"], "analysis"]))
    if attempt_sources is not None:
        grant["fields"] = list(dict.fromkeys([*grant["fields"], "attempts"]))
        grant["attempt_sources"] = [i for i in attempt_sources if can_read(i)]
    return grant


def read_stable(resolve, read):
    """실행이나 개정이 조회 도중 바뀌면 한 번만 다시 읽고, 또 바뀌면 409로 닫는다."""
    for _ in range(2):
        before = resolve()
        response = read()
        if resolve() == before:
            return response
    headers = (("Content-Type", "application/json; charset=utf-8"), ("Cache-Control", "private, no-store, max-age=0"),
               ("Vary", "Cookie, Authorization"), ("X-Content-Type-Options", "nosniff"))
    return 409, headers, json.dumps({"status": "mismatch"}).encode()
```

### 4.2 기존 연결 예시에서 바꿀 부분

기존 연결 인계 §4.3의 `make_app`에 `ledger_root` 인자를 더한다. `Path` 객체이며 Kernel을 만들 때 쓴 원장 루트와 같아야 한다. `inventory_access`는 그대로 두고, `work_access`부터 함수 끝까지를 아래로 바꾼다. `policy`의 `run_id`, `event_ids`, `evidence_ids`는 더 쓰지 않는다.

```python
        def work_access(work_id):             # 호출될 때마다 권한과 실행을 다시 확인한다
            if work_id not in policy.work_ids(user):
                return {"allowed": False}
            sources = None
            if policy.show_attempts:
                if work_id not in candidates:
                    candidates[work_id] = attempt_read.source_ids(kernel, work_id)
                sources = candidates[work_id]
            return build_grant(resolve_viewer_run(ledger_root, kernel, work_id), kernel,
                               scope=policy.scope(user), attempt_sources=sources,
                               can_read=lambda source: policy.can_read(user, work_id, source),
                               fields=["title", "stage", "next", "blocker", "finding", "event_text"])

        resource, query = path.rsplit("/", 1)[1], environ.get("QUERY_STRING", "")

        def read():
            return mount.read(inventory_access, work_access, method="GET", resource=resource, query_string=query)

        asked = parse_qs(query).get("work_id", [""])[0]
        if resource == "detail" and asked in policy.work_ids(user):
            code, headers, body = read_stable(lambda: resolve_viewer_run(ledger_root, kernel, asked), read)
        else:
            code, headers, body = read()
        return send(code, list(headers), body)
    return app
```

파일 위쪽에 두 줄을 더한다.

```python
from urllib.parse import parse_qs
from viewer_run_link import build_grant, read_stable, resolve_viewer_run
```

### 4.3 버전 조합

| Viewer | Workflow | Kernel | 받을 곳 |
|---|---|---|---|
| 0.7.5 | 1.6.84 | 0.7.52 | 기존 연결 인계 §3 |
| 0.7.6 | 1.6.85 | 0.7.52 | [Release](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261229-evidence-check-workflow-1685) |

두 줄을 섞지 않는다. 0.7.6 조합의 SHA-256은 Viewer `c8c8f795af7f528082b2cb5dacc4f9d3353fcd45ae5925f0b2233079b07bfc79`, Workflow `e9c5b27a54e858c2f38ecadba06c1ffbd77cc07420bfaf9cc14c8e2ca73719b8`, Kernel `c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a`이다.

## 5. 승인 후 격리 시험

별도 폴더·주소와 읽기 전용 사본을 쓴다. 원장 사본에는 `analysis_runs`를 함께 넣는다. 빠지면 모든 업무가 “실행 없음”으로 잘못 보인다. 예외 상황은 가상 자료로 만든다.

| 시험 | 합격 기준 |
|---|---|
| 상세·개정 | 문자열 개정과 정수 0에서 모두 상세가 열리고 확정 근거가 보인다 |
| 근거 분리 | 다른 실행, 두 실행에 겹친 근거, 권한 없는 근거가 보이지 않는다 |
| 실행 선택 | 1차 성공 뒤 2차 실패이면 “최근 분석 실행이 실패했습니다”가 보이고 1차 근거는 섞이지 않는다 |
| 실행 없음 | 실행 기록이 없는 업무에서 시도 비교표가 보이고 분석 근거는 0건이다 |
| 손상·모호 | 손상된 실행 기록, 후보가 둘 이상인 업무는 상세를 열지 않는다 |
| 조회 중 변경 | 실행을 한 번 바꾸면 새 실행만 보인다. 계속 바뀌면 409, 권한을 회수하면 403이다 |
| 보존 | 시험 전후 원장과 `analysis_runs`의 해시가 같다. 기존 메뉴와 Today 메모에 변화가 없다 |

다른 사용자나 다른 실행의 자료가 보이면 시험 주소를 즉시 끊는다. 되돌릴 때는 연결부의 이번 변경만 되돌린다. 기존 서비스, 원장, 메모, 공식 패키지는 건드리지 않는다.

## 6. 연결부로 해결되지 않는 것

| 남는 증상 | 이유 | 대응 |
|---|---|---|
| 설계를 등록하면 그 전에 확정한 원인 근거가 빠진다 | 공식 Viewer가 현재 설계와 일치하는 근거만 표시한다 | 누락 오류로 세지 않는다. 표시 방식 변경은 공식 스킬 개정으로 따로 판단한다 |
| 로컬 로그 분석 뒤 이전 실행이 이력에 없다 | 로그 분석이 현재 기록을 보관하지 않고 덮어쓴다 | 되살리거나 추정하지 않는다 |
| 근거 하나의 실행 ID가 서로 충돌하면 상세 전체가 닫힌다 | Kernel 조회가 충돌을 오류로 처리한다 | 해당 업무만 보류하고 원장은 고치지 않는다 |
| 시험 결과가 “근거” 목록에 없다 | 시험 근거는 보통 분석 실행 목록에 들어가지 않는다 | 시도 비교표에서 확인한다 |

자동 후보를 확정으로 바꾸거나 분석을 다시 실행해 빈 곳을 채우지 않는다.

## 7. 숫자 회신

행 번호 두 자리, 답 다섯 자리, 검산 두 자리다. 0은 미확인이다. 검산은 `(6 × 행번호 + a + 2b + 3c + 4d + 5e) % 11`이다.

| 행 | a | b | c | d | e | 모두 0 | 모두 1 |
|---|---|---|---|---|---|---|---|
| 13 · 읽기 전용 | 제한 위치 | 실행 기록 읽기 | ID별 권한 | 실행 기록 없는 업무 | 연결부만으로 적용 | `13 00000 01` | `13 11111 05` |
| 14 · 격리 시험 | 상세·개정 | 근거 분리·손상 차단 | 실행 선택·실행 없음 | 조회 중 변경·권한 회수 | 보존 | `14 00000 07` | `14 11111 00` |

13행은 §2 표의 1·2를 쓴다. b, c, e가 모두 1이어야 격리 시험으로 갈 수 있다. a가 2이면 사용자에게 먼저 알린다. 14행은 1 통과, 2 실패이며 한 자리에 여러 조건이 있으면 모두 통과해야 1이다. 회신에 업무·실행·근거 ID, 계정, 경로, 코드, 로그를 넣지 않는다.

## 8. 확인한 것과 하지 못한 것

- **PASS · 공개 환경의 가상 자료**　이 문서의 §4.1 코드를 그대로 꺼내 §4.3의 두 조합에서 각각 20개 항목을 시험했다. §4.2의 연결 변경도 두 조합에서 목록, 상세, 실행 없음, 다른 계정 403을 확인했다.
- **추정**　두 제한이 Linux 연결부에 있다는 판단. 13행 a로 확인한다.
- **NOT_RUN**　사내 연결부 적용, 실제 권한·업무 자료, 격리 시험, 독립 리뷰, 운영 전환. 공식 패키지와 원장은 바꾸지 않았다.
