"""Synthetic read-path probe for one Workflow/Kernel pair. Prints normalized JSON.
argv: workflow_pkg_parent kernel_parent integration_dir
"""
import hashlib, json, sys, tempfile
from pathlib import Path

wf_dir, k_dir, integ = sys.argv[1:4]
for p in (integ, k_dir, wf_dir):
    sys.path.insert(0, p)

import l1_fix_workflow, work_ledger_kernel
from work_ledger_kernel.kernel import WorkLedgerKernel
import preflight, boundary

W = "DEMO-ONE"

def setup(k):
    k.new(W, "BUG", "샘플 검증")
    r = k.load_record(W)
    for i in range(51):
        eid = "E-%d" % i
        text = "조건 %d" % i
        result = "FAIL" if i == 50 else "PASS"
        path = k.storage.evidence_dir(W) / (eid + ".json")
        data = json.dumps({"result": result}).encode()
        path.write_bytes(data)
        r["evidence_index"].append({"id": eid, "kind": "eval_after", "stage": "VERIFY",
            "sha256": hashlib.sha256(data).hexdigest(), "path": "evidence/" + path.name,
            "code_rev": None, "provider": "fixture", "provider_version": "1",
            "confidence_state": "HUMAN_CONFIRMED", "created_at": "2026-12-15T08:%02d:00+09:00" % i,
            "verification_result": result, "finding": text, "summary": text})
    k.storage.record_path(W).write_text(json.dumps(r))
    events = [{"event_id": "L-%d" % i, "at": "2026-12-15T07:%02d:00+09:00" % i, "type": "CURRENT_STATE",
               "text": "기준 %d" % i, "metadata": {"privacy_class": "WORK"}} for i in range(21)]
    (k.storage.work_dir(W) / "context.jsonl").write_text("".join(json.dumps(v) + "\n" for v in events))
    for i in range(2, 62):
        k.new("DEMO-%03d" % i, "BUG", "Work %d" % i)

def fingerprint(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}

out = {"versions": [l1_fix_workflow.__version__, work_ledger_kernel.__version__],
       "preflight": preflight.check()["status"]}
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    k = WorkLedgerKernel(root)
    setup(k)
    before = fingerprint(root)
    ids = [W] + ["DEMO-%03d" % i for i in range(2, 62)]
    grant = {"allowed": True, "scope": "viewer-session-1", "work_ids": ids,
             "fields": ["title", "state", "updated_at"], "complete": True}
    rev = k.work_read_revision(W)["revision"]
    access = {"work_id": W, "scope": "viewer-session-1", "revision": rev, "run_id": "RUN-1",
              "allowed": True, "complete": True,
              "event_ids": ["L-%d" % i for i in range(21)], "evidence_ids": ["E-%d" % i for i in range(51)],
              "fields": ["title", "stage", "next", "blocker", "analysis", "change", "finding", "event_text", "owner", "due", "regression"],
              "owner": "담당 A",
              "receipt": {"verified": True, "id": "RC-1", "work_id": W, "revision": rev, "run_id": "RUN-1", "evidence_id": "E-50"}}
    mount = boundary.IsolatedWork(k)
    out["ready"] = mount.read.__self__.ready
    def call(resource, qs):
        code, headers, body = mount.read(lambda: grant, lambda wid: dict(access) if wid == W else {"allowed": False},
                                         method="GET", resource=resource, query_string=qs)
        return code, json.loads(body)
    c1, p1 = call("works", "q=&focus=all&offset=0")
    out["works0"] = {"code": c1, "status": p1.get("status"), "total": p1.get("total"), "n": len(p1.get("items", [])),
                     "next": p1.get("next_offset"), "first": p1.get("items", [{}])[0] if p1.get("items") else None}
    if c1 == 200:
        c2, p2 = call("works", "q=&focus=all&offset=50&revision=" + p1["revision"])
        out["works1"] = {"code": c2, "status": p2.get("status"), "n": len(p2.get("items", [])), "next": p2.get("next_offset")}
        c3, p3 = call("works", "q=demo-061&focus=all&offset=0")
        out["search"] = {"code": c3, "ids": [x["id"] for x in p3.get("items", [])]}
    c4, d = call("detail", "scope=viewer-session-1&work_id=" + W)
    det = d.get("detail") or {}
    out["detail"] = {"code": c4, "status": d.get("status"), "identity_keys": sorted((d.get("identity") or {}).keys()),
                     "detail_status": det.get("status"), "evidence": len(det.get("evidence", [])), "events": len(det.get("events", [])),
                     "receipt": (det.get("receipt") or {}).get("id"), "stage": det.get("stage"), "owner": det.get("owner"),
                     "title": det.get("title"), "refs_has_E50": "E-50" in det.get("workflow_refs", [])}
    c5, d5 = call("detail", "scope=other&work_id=" + W)
    out["detail_wrong_scope"] = [c5, d5.get("status")]
    c6, d6 = call("detail", "scope=viewer-session-1&work_id=DEMO-002")
    out["detail_denied"] = [c6, d6.get("status")]
    c7, d7 = mount.read(lambda: grant, lambda w: access, method="POST", resource="works")[0], None
    out["post"] = c7
    out["ledger_unchanged"] = before == fingerprint(root)
print(json.dumps(out, ensure_ascii=False, sort_keys=True))
