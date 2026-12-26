# L1 code-analyzer Q9 재확인 Job 인계서 r0001

- 작성: 2026-12-26 KST · Work `L1-WORKSPACE-RAG-20261111-001`
- 대상: 사내 Linux 실행자(Kimi) 및 job-list 운영 담당
- 선행: [실제 코드 측정 질문지 r0002](./L1_CODE_ANALYZER_REALCODE_MEASUREMENT_QUESTIONS_HANDOFF_r0002_20261226_KST.md)
- 성격: **읽기 전용 재측정.** 소스를 고치지 않고 실행만 한다. 설치·배포·지식 저장을 요청하지 않는다.

## 1. 왜 다시 재는가

r0002 회신에서 SLTE(C++)의 `Q9=1`이었다. **원문에 없는 호출 관계가 나왔다**는 뜻이다. 원인을 재현해 code-analyzer를 고쳤다.

- 0.15.10까지는 말단 이름이 같은 정의가 하나뿐이면 연결했다. 그래서 `pendingList_.clear()` 같은 표준 컨테이너 호출이 분석 범위의 다른 클래스 메서드로 연결됐다.
- **0.15.11**(현재 정식 배포본)은 객체를 거친 호출을 멤버 선언으로 타입을 알 수 있을 때만 연결한다. 객체 없는 호출은 자기 클래스를 먼저 찾는다.

이번 측정은 **그 수정으로 관계가 실제로 몇 건 사라졌는지**를 기계로 센다. 사람이 5건을 눈으로 대조하던 Q9를 숫자로 바꾼 것이다.

## 2. 무엇을 세는가

같은 분석 결과에 0.15.10의 옛 규칙을 다시 적용해 비교한다.

| 값 | 뜻 |
|---|---|
| `removed` | 0.15.10은 연결했지만 0.15.11은 연결하지 않는 호출. **Q9의 거짓 관계 후보** |
| `added` | 0.15.11이 새로 연결한 호출. 자기 클래스 우선 규칙의 효과 |
| `moved` | 연결 대상이 다른 곳으로 바뀐 호출 |
| `kept` | 양쪽이 같은 대상으로 연결한 호출 |
| `N19` | 전체 호출 수. r0002에 없던 값이며 연결률은 `N6/N19`로 본다 |

`removed`가 0이면 그 모듈에는 이름만으로 맞춘 연결이 없었다는 뜻이다. 0보다 크면 그만큼 거짓 관계가 사라졌다.

## 3. 먼저 할 일 — 대상 지정 (사내)

**분석할 모듈 경로는 이 패키지에 넣지 않는다.** 저장소가 공개이기 때문이다. 사내에서 아래 파일을 한 번 만든다.

`~/l1sw-private-skills/job-list/data/config/q9-target.json`

```json
{
  "schema_version": 1,
  "targets": [
    {
      "label": "S",
      "code_root": "<브랜치 최상위>",
      "path": "<SLTE C++ 모듈 폴더>"
    },
    {
      "label": "L",
      "code_root": "<브랜치 최상위>",
      "path": "<Legacy LTE C 모듈 폴더>"
    }
  ]
}
```

r0002에서 쓴 것과 **같은 모듈**을 지정해야 숫자를 비교할 수 있다. 한 모듈만 재려면 그 항목만 남긴다.

## 4. 실행 방법 A — 바로 실행 (권장)

job-list 없이 아래 스크립트만으로 된다. 사람이 Linux에 접속할 수 있으면 이 쪽이 빠르다.

```sh
python3 -B q9_recheck.py --code-root <브랜치 최상위> --path <모듈> --label S
python3 -B q9_recheck.py --code-root <브랜치 최상위> --path <모듈> --label L
```

`--analyzer`를 주지 않으면 `~/l1sw-private-skills/code-analyzer/scripts/behavior_doc.py`를 쓴다. 설치본이 **0.15.11인지 먼저 확인**한다(`cat ~/l1sw-private-skills/code-analyzer/VERSION`). 아니면 Skill Updater로 갱신한 뒤 실행한다.

전체 스크립트는 부록에 있다.

## 5. 실행 방법 B — job-list 무인 실행

무인 실행은 job-list 새 버전 게시가 필요하다. **아직 게시하지 않았다.** 아래 세 가지를 다음 job-list 버전에 넣으면 된다.

1. `scripts/code_analyzer_q9_recheck_linux_job.py` (별도 전달)
2. `job_core.py`의 `BUILTIN_SAFE_PROFILES`에 프로필 추가

```json
{
  "enabled": true,
  "skill": "job-list",
  "entrypoint": "scripts/code_analyzer_q9_recheck_linux_job.py",
  "args": [],
  "timeout_sec": 3000,
  "retry": 0,
  "required_outputs": [
    "output/code_analyzer_q9/latest_result.json"
  ],
  "semantic_result_path": "output/code_analyzer_q9/latest_result.json",
  "semantic_result_required": true,
  "env": {},
  "parameters": {},
  "supersede_policy": {
    "enabled": false
  }
}
```

3. `requests/one-shot-jobs.json`

```json
{
  "schema_version": 1,
  "jobs": [
    {
      "expires_at": "2027-01-31T23:59:59+09:00",
      "job_id": "JOB-20261226-CA-Q9-RECHECK-01",
      "params": {},
      "platform": "linux",
      "priority": 60,
      "profile": "code-analyzer-q9-recheck-linux"
    }
  ]
}
```

**게시 전에 확인할 것**이 둘 있다.

- 0.4.41 후보가 미게시 상태다. 그 후보와 버전이 겹치지 않게 정해야 한다.
- 0.4.40의 `JOB-20261223-IA-CORE-DRIFT-V0440-01`이 대기열에 남아 있으면 새 Job이 `DRIFT_QUEUE_BUSY_OR_INVALID`로 막힌다. 이전 Job 종료 처리(0.4.41 후보의 D 항목)가 들어간 버전이어야 한다.

## 6. 회신 형식

모듈마다 두 줄이다. **숫자만** 보낸다.

```
S A: N1=.. N2=.. ... N18=.. N19=..
S Q9: ver=0.15.11 removed=.. moved=.. added=.. kept=..
L A: ...
L Q9: ...
```

`q9_detail_*.json`에는 어떤 호출이 사라졌는지 심볼 이름이 들어 있다. **사내에 두고 보내지 않는다.** 숫자가 뜻밖이면 그 파일을 사내에서 열어 확인한다.

## 7. 결과로 판정할 것

| 조건 | 뜻 |
|---|---|
| `removed > 0` | 거짓 관계가 그만큼 사라졌다. Q9 지적이 해소된 방향 |
| `removed = 0` | 그 모듈에는 애초에 이름만으로 맞춘 연결이 없었다. Q9의 1건은 다른 원인일 수 있다 |
| `N6`이 이전보다 많이 줄었다 | 정확해진 대신 그림이 더 비어 보인다. 관계 표 우선 판단을 유지 |
| `added > 0` | 자기 클래스 우선 규칙이 실제로 연결을 늘렸다 |

이 측정은 **남은 연결이 모두 옳은지는 말해주지 않는다.** 그것은 여전히 원문 대조가 필요하다.

## 8. 한계

- 합성 코드로만 검증했다. 실제 SLTE·LTE 코드에서 돌린 적이 없다.
- 해소는 어휘 수준이다. virtual 디스패치, overload, 매개변수·지역 변수를 거친 호출은 여전히 연결하지 않는다.
- 분석 대상 파일 수 상한(기본 300)과 2MB 초과 파일 제외는 그대로다.
- `removed`에 든 호출이 전부 거짓 관계라고 단정하지 않는다. 옳았던 연결이 함께 빠졌을 수 있으므로 표본을 사내에서 본다.

## 부록. `q9_recheck.py`

~~~python
# -*- coding: utf-8 -*-
"""Q9 recheck: how many call relations did code-analyzer 0.15.11 stop asserting?

Runs behavior-doc on one module, then applies the 0.15.10 rule (one definition with a
matching leaf name wins) to the same facts and reports the difference. Read-only on the
source. Symbol names stay in the local detail file; the two printed lines are numbers only.

    python3 -B q9_recheck.py --code-root <BRANCH> --path <MODULE> [--analyzer <behavior_doc.py>]
                             [--out <DIR>] [--label S]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOME_ANALYZER = Path.home() / "l1sw-private-skills" / "code-analyzer" / "scripts" / "behavior_doc.py"


def old_rule_index(functions):
    """0.15.10 build_defined_map: qualified name and leaf name, deduplicated."""
    index = {}
    for f in functions:
        for key in dict.fromkeys((f["name"], f["name"].split("::")[-1])):
            index.setdefault(key, []).append(f)
    return index


def old_rule_target(index, callee):
    """0.15.10 find_defined_target: exactly one definition, else unresolved."""
    direct = index.get(callee) or []
    if len(direct) == 1:
        return direct[0]
    leaf = index.get(callee.split("::")[-1]) or []
    if len(leaf) == 1:
        return leaf[0]
    return None


def owner_of(f):
    return "%s.%s" % (f["owner"], f["name"].split("::")[-1])


def compare(facts):
    """Per call: what the old rule linked versus what this version linked."""
    functions = facts["functions"]
    index = old_rule_index(functions)
    edges = {}
    for e in facts["edges"]:
        edges.setdefault((e["from_name"], e["line"]), []).append(e)

    removed, moved, added, kept = [], [], [], 0
    total_calls = 0
    for f in functions:
        for call in f.get("calls") or []:
            total_calls += 1
            callee = call["callee"]
            leaf = callee.split("::")[-1]
            old = old_rule_target(index, callee)
            new = None
            for e in edges.get((f["name"], call["line"]), []):
                if e["to_name"].split("::")[-1] == leaf and e["resolved"]:
                    new = e
                    break
            row = {"caller": f["name"], "caller_owner": f["owner"], "callee": callee,
                   "file": f["file"], "line": call["line"], "via": call.get("via", ""),
                   "old_target": owner_of(old) if old else None,
                   "new_target": ("%s.%s" % (new["to_owner"], new["to_name"].split("::")[-1])) if new else None}
            if old and not new:
                removed.append(row)
            elif old and new:
                if row["old_target"] == row["new_target"]:
                    kept += 1
                else:
                    moved.append(row)
            elif new and not old:
                added.append(row)
    return {"total_calls": total_calls, "kept": kept, "removed": removed, "moved": moved, "added": added}


def a_line(facts, md):
    functions, classes, edges = facts["functions"], facts["classes"], facts["edges"]
    leaf_count = {}
    for f in functions:
        key = f["name"].split("::")[-1]
        leaf_count[key] = leaf_count.get(key, 0) + 1
    unresolved = [e for e in edges if not e["resolved"]]
    ambiguous = [e for e in unresolved if leaf_count.get(e["to_name"].split("::")[-1], 0) >= 2]
    block = md.split("```mermaid", 1)
    diagram = block[1].split("```", 1)[0] if len(block) > 1 else ""
    lines = [x.strip() for x in diagram.splitlines()]
    tail = block[1].split("```", 1)[1].split("## 3.", 1)[0] if len(block) > 1 else ""
    omitted = 0
    for row in tail.splitlines():
        if "그림에서 제외" in row:
            for word in row.split():
                if word.endswith("건은") and word[:-2].isdigit():
                    omitted = int(word[:-2])
    return [
        len(facts["source_files"]), len(functions), len(classes),
        sum(1 for c in classes if c["bases"]),
        len(edges), sum(1 for e in edges if e["resolved"]), len(ambiguous),
        len(unresolved) - len(ambiguous),
        sum(1 for f in functions if f.get("owner_kind") == "CLASS"),
        sum(1 for f in functions if f.get("owner_kind") == "QUALIFIED"),
        sum(1 for f in functions if f.get("owner_kind") == "FILE"),
        1 if "classDiagram" in lines else 2 if "flowchart LR" in lines else 0,
        sum(1 for x in lines if " <|-- " in x), sum(1 for x in lines if " --> " in x), omitted,
        len(facts["scenarios"]), sum(len(s["flow"]) for s in facts["scenarios"]),
        sum(1 for f in functions if f.get("compile_condition_present")),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code-root", required=True)
    ap.add_argument("--path", required=True)
    ap.add_argument("--analyzer", default=str(HOME_ANALYZER))
    ap.add_argument("--out")
    ap.add_argument("--label", default="S")
    args = ap.parse_args()

    analyzer = Path(args.analyzer).expanduser().resolve()
    if not analyzer.is_file():
        print("Q9 ERROR: analyzer not found: %s" % analyzer)
        return 3
    version = (analyzer.parents[1] / "VERSION").read_text(encoding="utf-8").strip()

    temp = None
    out = Path(args.out).expanduser() if args.out else None
    if out is None:
        temp = tempfile.TemporaryDirectory()
        out = Path(temp.name)
    out.mkdir(parents=True, exist_ok=True)
    try:
        env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
        run = subprocess.run([sys.executable, "-B", str(analyzer), "--code-root", args.code_root,
                              "--path", args.path, "--output-root", str(out), "--title", "q9"],
                             capture_output=True, text=True, env=env, timeout=3600)
        facts_path = out / "behavior_facts.json"
        if run.returncode != 0 or not facts_path.is_file():
            print("Q9 ERROR: behavior-doc failed rc=%d %s" % (run.returncode, (run.stdout + run.stderr)[-200:]))
            return 4
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
        md = (out / "CODE_BEHAVIOR.md").read_text(encoding="utf-8")
        values = a_line(facts, md)
        diff = compare(facts)
        detail = {"analyzer_version": version, "code_root": args.code_root, "path": args.path,
                  "a_line": values, "total_calls": diff["total_calls"], "kept": diff["kept"],
                  "removed_count": len(diff["removed"]), "moved_count": len(diff["moved"]),
                  "added_count": len(diff["added"]),
                  "removed_samples": diff["removed"][:20], "moved_samples": diff["moved"][:20],
                  "added_samples": diff["added"][:20]}
        detail_path = (Path(args.out).expanduser() if args.out else Path.cwd()) / ("q9_detail_%s.json" % args.label)
        detail_path.parent.mkdir(parents=True, exist_ok=True)
        detail_path.write_text(json.dumps(detail, ensure_ascii=False, indent=1), encoding="utf-8")

        print("%s A: %s" % (args.label, " ".join("N%d=%d" % (i, v) for i, v in enumerate(values, 1))
                            + " N19=%d" % diff["total_calls"]))
        print("%s Q9: ver=%s removed=%d moved=%d added=%d kept=%d"
              % (args.label, version, len(diff["removed"]), len(diff["moved"]), len(diff["added"]), diff["kept"]))
        print("detail (로컬 보관, 전송 금지): %s" % detail_path)
        return 0
    finally:
        if temp:
            temp.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
~~~
