#!/usr/bin/env python3
"""Build a curated current index while surfacing unclassified new handoffs."""
import argparse
import json
import re
import subprocess
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "handoffs/README.md"
START = "<!-- BEGIN HANDOFF_CURRENT_INDEX: managed by scripts/build_handoff_current_index.py -->"
END = "<!-- END HANDOFF_CURRENT_INDEX -->"
DOC = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.md\Z")


def run(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout


def safe(value):
    if not isinstance(value, str) or not value.strip() or any(c in value for c in "\r\n|[]<>"):
        raise ValueError("Invalid index label: " + repr(value))
    return value.strip()


def document(name):
    if not isinstance(name, str) or not DOC.fullmatch(name) or name == "README.md":
        raise ValueError("Invalid handoff path: " + repr(name))
    path = ROOT / "handoffs" / name
    if not path.is_file() or path.is_symlink() or path.stat().st_size > 300000:
        raise ValueError("Missing or unsafe handoff: " + name)
    return name


def upload_times():
    """Map each top-level handoff to the commit time (epoch) that first added it."""
    times, stamp = {}, None
    log = run("log", "--diff-filter=A", "--no-renames", "--format=@%ct", "--name-only", "--", "handoffs/")
    for row in log.splitlines():
        if row.startswith("@"):
            stamp = int(row[1:])
        elif row.endswith(".md") and Path(row).parent == Path("handoffs"):
            times[Path(row).name] = stamp  # git log is newest first, so the first upload wins
    return times


def kst(stamp):
    if stamp is None:
        return "미확인"
    return datetime.fromtimestamp(stamp, timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M")


def build():
    data = json.loads((ROOT / "handoffs/current-index.json").read_text(encoding="utf-8"))
    if data.get("schema") != "HANDOFF_CURRENT_INDEX_V1":
        raise ValueError("Unexpected schema")
    baseline = data["baseline_commit"]
    if not re.fullmatch(r"[a-f0-9]{40}", baseline):
        raise ValueError("Bad baseline SHA")
    run("cat-file", "-e", baseline + "^{commit}")
    projects = data["projects"]
    if not projects:
        raise ValueError("Missing projects")
    rows, included, ids = [], set(), set()
    times = upload_times()

    def entry(name, label=None):
        link = "[`" + name + "`](" + name + ")"
        return link + " · 올린 시간 " + kst(times.get(name)) + (" · " + label if label else "")

    for p in projects:
        key = safe(p["id"])
        if key in ids:
            raise ValueError("Duplicate project")
        ids.add(key)
        name = document(p["primary"])
        included.add(name)
        documents = [name]
        links = ["[" + safe(p["primary_label"]) + "](" + name + ")"]
        for r in p.get("related", []):
            name = document(r["file"])
            included.add(name)
            documents.append(name)
            links.append(entry(name, "[" + safe(r["label"]) + "](" + name + ")"))
        dates = [run("log", "-1", "--format=%ct", "--", "handoffs/" + doc).strip() for doc in documents]
        updated = kst(max(int(d) for d in dates)) if all(dates) else "미확인"
        rows.append((updated, key, safe(p["title"]), links,
                     safe(p["status"]), safe(p["next_action"])))
    changed = run("diff", "--name-only", baseline, "HEAD", "--", "handoffs/").splitlines()
    # Only top-level handoffs/*.md are handoffs (same rule as the workflow trigger
    # and build_handoff_history.py); files in subfolders such as templates are skipped.
    pending = sorted({Path(p).name for p in changed
                      if Path(p).parent == Path("handoffs") and p.endswith(".md")
                      and Path(p).name not in included and Path(p).name != "README.md"
                      and (ROOT / p).is_file()})
    for name in pending:
        document(name)
    groups = [
        ("Viewer와 화면 관리", ("viewer-workflow-ledger", "viewer-skill-management",
                            "viewer-joblist", "viewer-analyzer")),
        ("분석과 지식", ("issue-analyzer-rca", "issue-analyzer-l1hub", "clpr-workspace-history",
                      "recovery", "updater", "source-map")),
        ("협업과 운영", ("l1hub-cowork", "job-mcp", "joblist-opencode-call", "joblist-self-debug", "joblist-knowledge-night", "part-operation-agent", "control-center")),
    ]
    known = {k for _, keys in groups for k in keys}
    groups.append(("기타", sorted(ids - known)))
    by_id = {r[1]: r for r in rows}
    primary = {p["id"]: p["primary"] for p in projects}
    listed = {Path(p).name for p in run("ls-files", "--", "handoffs/").splitlines()
              if Path(p).parent == Path("handoffs")}
    recent = sorted((n for n in times if n != "README.md" and n in listed and DOC.fullmatch(n)),
                    key=lambda n: (-times[n], n))[:10]
    lines = [START, "# L1 업무 인계", "",
             f"**최신 인계서 {len(rows)}개** · 등록 검토 대기 {len(pending)}개 · 한국 시간 기준", "",
             "[Viewer와 화면 관리](#viewer와-화면-관리) · [분석과 지식](#분석과-지식) · [협업과 운영](#협업과-운영) · [이력](#이전-기록)", "",
             "## 최근 올린 문서", ""]
    for name in recent:
        lines.append(f"- **{kst(times[name])}**　[`{name}`]({name})")
    lines += ["", "> 올린 시간은 문서를 처음 게시한 한국 시간입니다. 분야별 상세의 날짜는 보완 문서를 포함한 최근 변경일입니다. 설치·적용 여부는 분야별 상세에서 확인하세요.", ""]
    for heading, keys in groups:
        entries = [by_id[k] for k in keys if k in by_id]
        if not entries:
            continue
        lines += ["## " + heading, "", "| 업무 | 최신 인계서와 문서 이름 |", "|---|---|"]
        for _, key, title, links, _, _ in entries:
            name = primary[key]
            lines.append(f"| {title} | {links[0]}<br>`{name}`<br>올린 시간 {kst(times.get(name))} |")
        if "viewer-workflow-ledger" in keys and "viewer-workflow-ledger" in primary:
            filename = primary["viewer-workflow-ledger"]
            lines += ["", f"**[Windows 인계서 원본 다운로드](https://github.com/wonhwipark/L1Work/raw/refs/heads/main/handoffs/{filename})** · [HTML과 ZIP](#viewer-다운로드)"]
        lines += ["", "<details>", f"<summary>{heading} · 진행 상태와 다음 조치, 관련 문서</summary>", ""]
        for date, _, title, links, status, action in entries:
            lines += [f"**{title}** · {date}", "", f"- 상태　{status}", f"- 다음 조치　{action}"]
            if links[1:]:
                lines.append("- 관련 문서")
                lines += ["  - " + link for link in links[1:]]
            lines.append("")
        lines += ["</details>", ""]
    lines += ["## 등록 검토", "", "<details>",
              f"<summary>미분류 문서 {len(pending)}개 보기</summary>", "",
              "정본 미분류 / 실제 적용 미확인 · 검토 후 [인덱스](current-index.json)에 등록하세요.", ""]
    for name in sorted(pending, key=lambda n: (-times.get(n, 0), n)):
        lines.append("- " + entry(name))
    lines += ["", "</details>", "", END]
    original = README.read_text(encoding="utf-8")
    if original.count(START) != original.count(END) or original.count(START) > 1:
        raise ValueError("Invalid index markers")
    block = "\n".join(lines)
    if START in original:
        before, rest = original.split(START, 1)
        _, after = rest.split(END, 1)
        return before + block + after
    return block + "\n\n---\n\n## 기존 인계서 이력 (작성 당시 기준)\n\n" + original


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    opts = parser.parse_args()
    expected = build()
    actual = README.read_text(encoding="utf-8")
    if opts.check:
        if actual != expected:
            raise SystemExit("README_INDEX_STALE")
        print("README_INDEX=PASS")
    elif actual != expected:
        README.write_text(expected, encoding="utf-8")
        print("README_INDEX=UPDATED")
    else:
        print("README_INDEX=UNCHANGED")
