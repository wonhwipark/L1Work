"""격리 시험용 Linux 연결부. 공식 패키지 밖에 두며 쓰기·기동 기능은 없다."""
import hashlib
import json
import os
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

try:
    import knowledge_read  # Viewer 0.8.3부터 있다. 없으면 업무 화면만 연다.
except ImportError:
    knowledge_read = None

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


# 이 연결부가 말하는 방식의 번호. 패키지가 다른 번호를 요구하면 시작하지 않는다.
LINK_CONTRACT = 1
# contract.json이 없던 이전 버전. 되돌릴 때만 쓰며 더 늘리지 않는다.
OLD = [["1.6.85", "0.7.52"]]
LEGACY = {"0.7.5": [["1.6.84", "0.7.52"]], "0.7.6": OLD, "0.7.7": OLD, "0.7.8": OLD + [["1.6.86", "0.7.53"]],
          "0.8.0": OLD + [["1.6.86", "0.7.53"]], "0.8.1": OLD + [["1.6.86", "0.7.53"]]}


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


def supported(release):
    """이 Viewer가 함께 쓸 수 있는 (Workflow, Kernel) 조합. 연결 방식이 다르면 열지 않는다.

    0.8.2부터는 패키지의 contract.json이 정한다. 그래서 새 Viewer가 나와도 이 파일을 고치지 않는다.
    """
    path = release / "integration/contract.json"
    if not path.exists():
        return LEGACY.get(release.name)
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    _check(data.get("viewer") == release.name and data.get("link_contract") == LINK_CONTRACT)
    pairs = data.get("pairs")
    _check(isinstance(pairs, list) and pairs and all(
        isinstance(p, list) and len(p) == 2 and all(isinstance(v, str) for v in p) for p in pairs))
    return pairs


def _knowledge(release, policy):
    """지식 목록 파일의 경로와 화면. 환경 변수나 화면 파일이 없으면 이 기능은 없는 것으로 본다."""
    catalog, page = os.environ.get("WORK_KNOWLEDGE_CATALOG"), release / "dist/knowledge/index.html"
    if not catalog or knowledge_read is None or not page.is_file():
        return None, None, lambda: False
    return catalog, page.read_bytes(), lambda: getattr(policy, "show_knowledge", False) is True


def make_app(kernel, policy, html_file, *, verified_empty=(), prefix="/work-test/"):
    """호스트는 인증된 별도 시험 주소에만 연결한다."""
    html = Path(html_file).resolve(strict=True)
    release = Path(boundary.__file__).resolve().parents[1]
    pairs = supported(release)
    _check(html == release / "dist/work/index.html" and pairs)
    _check(prefix.startswith("/") and prefix.endswith("/") and prefix != "/")
    empty = frozenset(verified_empty)
    page, mount = html.read_bytes(), boundary.IsolatedWork(kernel)
    catalog, catalog_page, knowledge_on = _knowledge(release, policy)

    def handle(env):
        user = policy.user(env)
        if user is None:
            return _reply(401, "denied")
        if env["REQUEST_METHOD"] != "GET":
            code, headers, body = _reply(405, "unavailable")
            return code, headers + (("Allow", "GET"),), body
        path = env.get("PATH_INFO", "")
        # 지식 목록은 원장을 쓰지 않으므로 업무용 버전 확인보다 먼저 답한다. 주소의 뒤쪽 값은 읽지 않는다.
        if path in (prefix + "knowledge/", prefix + "knowledge/api/list") and knowledge_on():
            if path == prefix + "knowledge/":
                return 200, (("Content-Type", "text/html; charset=utf-8"),) + HEADERS[1:], catalog_page
            answer = knowledge_read.reply(catalog, policy.scope(user))
            if policy.user(env) != user or not knowledge_on():
                raise PermissionError
            return answer
        if path not in (prefix, prefix + "api/works", prefix + "api/detail"):
            return _reply(404, "unavailable")
        check = preflight.check()
        if not mount.ready or check["status"] != "PASS" or check["checks"]["combination"]["loaded"] not in pairs:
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
            code, headers, body = mount.read(inventory, lambda w: {"allowed": False}, method="GET",
                                             resource="works", query_string=query)
            if code == 200 and knowledge_on():
                body = json.dumps({**json.loads(body), "knowledge": True}, ensure_ascii=False).encode()
            return code, headers, body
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
