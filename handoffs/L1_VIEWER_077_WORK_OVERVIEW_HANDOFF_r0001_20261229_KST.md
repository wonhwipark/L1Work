# Work 상세를 업무 이해 화면으로 확인하기 · Viewer 0.7.7과 문서 링크

**r0001 · 2026-12-29 KST · L1-WORKSPACE-RAG-20261111-001 · 업무 GPT 및 Linux 실행 담당자용**

**이번 목표**　10c에서 비교표는 보였지만 30초 안에 이해하기 어려웠다. Viewer 0.7.7은 업무 목적, 기술적 원인, 최종안, 남은 과제와 기존 문서 링크를 맨 위에 놓고, 시도별로 바꾼 점과 이유를 바로 아래에 보여 준다. 같은 격리 시험 주소에서 이 화면을 실제 업무로 다시 확인한다.

**현재 단계**　가상 업무 시험만 통과했다. 다음 회신은 **15행 한 줄**이다. 10행의 a·b·d·e와 14행은 다시 보내지 않는다. 10c는 15행 b로 대신한다.

[실행 연결 r0003](L1_VIEWER_WORK_RUN_EVIDENCE_HANDOFF_r0003_20261229_KST.md)의 준비 사항(§3), 중단 조건(§5), 운영 전환 조건(§6)은 그대로 쓴다. 바뀌는 것은 Viewer 패키지 하나와 연결부 파일 하나다.

## 1. 업무 GPT에 한 번 전달할 요청

```text
저장소 wonhwipark/L1Work · 브랜치 main
handoffs/L1_VIEWER_077_WORK_OVERVIEW_HANDOFF_r0001_20261229_KST.md
Work L1-WORKSPACE-RAG-20261111-001. 범위는 기존 격리 시험 주소에서 Viewer 0.7.7 화면을 다시 확인하는 것까지다.
이미 통과한 10행 a·b·d·e와 14행 시험을 처음부터 반복하지 않는다.
업무 GPT는 Linux 담당자에게 시험 요청 한 건을 전달하고 결과를 판정한다.
Linux 담당자는 §2의 조합과 §3의 연결부를 시험 주소에만 적용하고 §4를 확인한다.
문서 폴더, 주소, 문서별 권한은 사내에서 정하고 회신에 적지 않는다.
공식 스킬·원장·문서 원본·운영 서비스·메모·예약·권한을 바꾸지 않는다. 메뉴 전환은 제외한다.
결과는 현장 시험 기록에 남기고 §5의 15행만 회신한다.
```

문서 열람만으로 실행 권한이 생기지 않는다. 기존 사용자 지시와 허용된 실행 환경을 기준으로 판단한다.

## 2. 고정 조합

| 패키지 | SHA-256 |
|---|---|
| [Viewer 0.7.7](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-viewer-077/l1-workspace-viewer_v0_7_7_1229.zip) | `32062e5d00de058c9892310167062b75e87b79fb68916b65dea778c5f68bf17e` |
| [Workflow 1.6.85](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-viewer-077/l1-fix-workflow_v1_6_85_1229.zip) | `e9c5b27a54e858c2f38ecadba06c1ffbd77cc07420bfaf9cc14c8e2ca73719b8` |
| [Kernel 0.7.52](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-viewer-077/work-ledger-kernel_v0_7_52_1229.zip) | `c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a` |

r0003의 조합 B를 썼다면 Viewer만 바꾼다. 조합 A(Workflow 1.6.84)를 썼다면 Workflow도 1.6.85로 바꾼다. 이 연결부는 Viewer 0.7.7을 위 조합에서만 연다.

[별도 폴더 설치 절차](L1_VIEWER_073_SEPARATE_INSTALL_PROCEDURE_r0001_20261229_KST.md)를 파일명, 버전, 해시만 바꿔 따른다. 결과가 `STAGED`, `active: UNCHANGED`이고 서비스 계정의 `preflight.py`가 `PASS`여야 한다. 0.7.6 폴더는 지우지 않는다.

## 3. 연결부 바꾸기

### 3.1 파일

아래 코드를 새 이름의 시험 폴더에 `viewer_run_link.py`로 저장한다. UTF-8, BOM 없음, LF, 마지막 줄바꿈 한 개 기준 **16,664 bytes**, SHA-256 `a513d2e0a5ad5b039c57d36e3fc628958c873adb2dffccc19ca7f607307dbdae`이다. r0003의 실행 선택과 근거 연결 함수는 한 글자도 바꾸지 않았다. 예전 파일은 복귀용으로 남긴다.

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
from urllib.parse import parse_qs, quote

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


DOCS = (("요약", "README", "README.md"), ("요약", "문서 안내", "문서안내.md"), ("요약", "이슈 개요", "ISSUE_OVERVIEW.md"),
        ("설계", "현재 설계", "DESIGN_CURRENT.md"), ("설계", "수정 설계", "수정설계.md"),
        ("설계", "구현 설계", "IMPLEMENTATION.md"), ("설계", "MSC", "MSC_VIEW.md"), ("설계", "요구사항", "REQUIREMENTS.md"),
        ("분석", "논의와 원인", "WORK_DISCUSSION.md"), ("분석", "수정 논의", "수정논의.md"), ("분석", "코드 사실", "CODE_FACTS.md"),
        ("검증", "시도 이력", "시도이력.md"), ("검증", "수정 노트", "CODE_CHANGE_NOTE.md"))
FOLDERS = {"design": "설계", "analysis": "분석", "verification": "검증"}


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


def work_documents(docs_root, base_url, wid, can_open, can_read):
    """기존 업무 문서의 링크. 파일을 만들거나 옮기거나 읽어서 내보내지 않는다.

    docs_root: 게시된 Work 문서 사본의 최상위 폴더(works/<Work ID>/ 포함).
    base_url: 그 폴더가 열리는 기존 주소. 같은 서버 경로(/...) 또는 https 주소.
    can_open(rel): 이 사용자가 그 문서를 열 수 있으면 True. can_read(id): 근거 ID 권한.
    """
    _check(WORK.fullmatch(wid) and ".." not in wid)
    folder = Path(docs_root) / "works" / wid
    base = base_url.rstrip("/") + "/works/" + quote(wid) + "/"

    def usable(rel):
        parts = Path(rel).parts
        if not parts or Path(rel).is_absolute() or ".." in parts:
            return False
        steps = [folder.joinpath(*parts[:n]) for n in range(len(parts) + 1)]
        return not any(p.is_symlink() for p in steps) and steps[-1].is_file() and can_open(rel) is True

    out = [dict(group=g, label=label, path=base + quote(rel)) for g, label, rel in DOCS if usable(rel)]
    mapping = folder / "state" / "artifact_publish_map.json"
    if not mapping.is_symlink() and mapping.is_file():
        data = json.loads(mapping.read_text(encoding="utf-8"))
        _check(data.get("work_id") == wid and isinstance(data.get("entries"), list))
        count = Counter()
        for row in sorted(data["entries"], key=lambda x: str(x.get("published_path"))):
            rel, eid = row.get("published_path"), row.get("evidence_id")
            if not isinstance(rel, str) or not _id(eid):
                continue
            parts = Path(rel).parts
            group = FOLDERS.get(parts[1]) if len(parts) == 3 and parts[0] == "artifacts" else None
            # 사람이 읽는 보고서만 싣는다. 원시 JSON은 README에서 계속 열 수 있다.
            if not group or count[group] >= 4 or Path(rel).suffix.lower() not in (".md", ".html", ".pdf"):
                continue
            if can_read(eid) and usable(rel):
                count[group] += 1
                out.append(dict(group=group, label=Path(rel).stem.split("__")[0][:60], path=base + quote(rel)))
    return out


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
            if getattr(policy, "show_overview", False) is True:
                g["fields"].append("overview")
                links = getattr(policy, "documents", None)
                g["documents"] = links(user, wid, allowed) if callable(links) else []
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
            if "overview" in grant["fields"] and getattr(policy, "show_overview", False) is not True:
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
    pairs = {"0.7.5": ["1.6.84", "0.7.52"], "0.7.6": ["1.6.85", "0.7.52"],
             "0.7.7": ["1.6.85", "0.7.52"]}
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

### 3.2 설정 두 가지

기존 `policy`의 다섯 항목(`user`, `scope`, `work_ids`, `can_read`, `show_attempts`)은 그대로 두고 두 가지를 더한다.

| 항목 | 넣을 것 | 없거나 틀리면 |
|---|---|---|
| `show_overview` | 정확히 `True`. `show_attempts`도 `True`여야 한다 | 0.7.6과 같은 상세 화면 |
| `documents(user, wid, can_read)` | 이 사용자에게 열람을 허용한 기존 문서의 링크 목록 | 링크만 빠지고 나머지는 표시 |

```python
show_overview = True

@staticmethod
def documents(user, wid, can_read):
    return viewer_run_link.work_documents(
        docs_root,         # 게시된 Work 문서의 최상위 폴더. 아래에 works/<Work ID>/ 가 있다
        docs_url,          # 그 폴더가 열리는 기존 주소. 같은 서버의 /경로 또는 https 주소
        wid,
        lambda rel: can_open_document(user, wid, rel),  # 문서별 열람 권한. True일 때만 표시
        can_read)
```

- `docs_root`와 `docs_url`은 이미 쓰는 문서 게시 위치다. 새로 게시하거나 옮기지 않는다. 기존 주소의 로그인과 권한도 그대로 쓴다.
- `can_open_document`는 기존 문서 권한 함수다. 판단할 수 없으면 `False`를 돌려준다. 업무를 볼 수 있다는 이유만으로 모든 문서를 허용하지 않는다.
- 없는 파일, 심볼릭 링크, `works/<Work ID>/` 밖의 파일은 링크에서 빠진다. http 전체 주소와 물음표가 붙은 주소도 표시하지 않는다.
- 문서 폴더가 다른 구조라면 `work_documents` 대신 `[{"group": "설계", "label": "HLD", "path": "/..."}]` 형식으로 직접 돌려줘도 된다. `group`은 요약, 설계, 분석, 검증 중 하나다.
- 문서별 권한을 확인할 수 없으면 `documents`를 넣지 않고 시험한다. 이때 15행 c는 3이다.

## 4. 확인할 것

| 회신 위치 | 확인 | 통과 기준 |
|---|---|---|
| 15a | 설치와 화면 | §2 조합의 사전 검사 `PASS`. 머리글에 Viewer 0.7.7. 시도 3회 이상인 업무를 열면 맨 위에 업무 목적이 보인다 |
| 15b | 30초 이해 | 실제 사용자가 처음 연 뒤 다른 문서를 열지 않고 30초 안에 답한다. ① 왜 하는 업무인가 ② 원인은 ③ 최종안과 차수, 또는 미채택 ④ 앞 시도가 실패한 이유 ⑤ 남은 일 |
| 15c | 문서 링크 | README와 설계·분석·검증 문서 중 있는 것이 모두 보이고 열린다. 없는 문서의 링크는 없다 |
| 15d | 권한 | 권한 없는 문서의 링크가 보이지 않는다. 원인을 적은 기록 하나를 빼면 그 내용이 응답에 없고, 요약에 일부 기록을 반영하지 않았다는 안내가 나온다 |
| 15e | 보존과 되돌리기 | `show_overview`를 끄면 이전 상세 화면. 시험 전후 읽기 전용 원장 사본, 문서 원본, 기존 메인 화면의 해시가 같다 |

**15b를 정하는 법**　다섯 질문에 모두 답하면 1이다. 화면을 읽었는데 이해하기 어려우면 2다. 화면은 이해했지만 "미기록"이어서 답할 수 없는 질문이 있으면 3이다. 3은 화면 문제가 아니라 원장 기록의 문제이며, 다음 단계인 Workflow와 Kernel 개선 대상이다.

**README와 다를 수 있는 한 가지**　채택한 뒤에 다음 할 일을 새로 적으면 Viewer는 최신 것을, README는 채택 때 문장을 보여 준다. 이 차이 하나는 실패로 세지 않는다. README는 다음 단계에서 맞춘다.

r0003 §5의 중단 조건이 생기면 시험 주소를 즉시 분리한다.

## 5. 숫자 한 줄 회신

`15 abcde 검산` 형식이다. 검산은 `(6 × 15 + a + 2b + 3c + 4d + 5e) % 11`을 두 자리로 적는다. 1은 통과, 2는 실패, 0은 미실행이다. 3은 b와 c에만 쓴다.

| 행 | a | b | c | d | e | 모두 미실행 | 모두 통과 |
|---|---|---|---|---|---|---|---|
| 15 | 설치·화면 | 30초 이해 | 문서 링크 | 권한 | 보존·되돌리기 | `15 00000 02` | `15 11111 06` |

b만 3이고 나머지가 통과면 `15 13111 10`이다. 회신에 경로, 주소, 계정, 업무 ID, 문서 이름, 오류 원문을 넣지 않는다.

**운영 전환은 별도 판정이다.** 모두 통과해도 r0003 §6의 메모 경로 확인, 복귀 연습, 별도 승인이 남는다.

## 6. 확인한 것과 하지 못한 것

- **PASS · 가상 업무**　[Release 게시 시험](https://github.com/wonhwipark/L1Work/actions/runs/52518526021)에서 지원하는 네 조합의 응답이 0.7.6과 같고 섞인 조합은 닫혔다. 연결부를 거친 새 요약 검사 71개와 Chrome 화면 검사도 통과했다. 검사 내용은 숨긴 기록과 비공개 기록의 미노출, 정정된 원인, 상충하는 원인, 최신 할 일, 잘못된 링크, 조회 중 권한 회수(403)와 링크 변경(409), POST 405, 원장 해시 불변이다. [시험 코드](https://github.com/wonhwipark/L1Work/tree/release/l1-viewer-077-stable-20261229/release-request/review)
- **화면에 아직 없는 것**　최종안을 고른 이유는 Kernel 0.7.52에 적을 항목이 없어 표시하지 않는다. 빈 항목을 채우도록 묻는 기능도 다음 단계다.
- **NOT_RUN**　r0003의 실행 선택 시험 71개는 다시 돌리지 않았다. 해당 함수가 같다는 것만 대조했다. 사내 설치, 실제 문서 주소와 권한, 실제 사용자 30초 확인, 독립 리뷰, 운영 전환도 하지 않았다.
