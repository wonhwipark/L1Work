# code-analyzer 0.15.12 사내 재확인 인계서 r0001

- 작성: 2026-12-28 KST
- 대상: 사내 Linux agent와 사용자
- 목적: 앞서 측정한 Legacy LTE(C) 모듈을 0.15.12로 다시 재서, 관계 표를 쓸 수 있는지 정한다.
- 읽기 전용이다. 소스, 지식, 이전 결과를 바꾸지 않는다. 모델 호출은 스크립트에 없다.

## agent에 줄 문장

> 이 인계서의 1~3단계를 순서대로 수행하고 `A:` 줄을 그대로 보여줘. 오류가 나면 고치거나 재설치하지 말고 그 줄만 보여주고 멈춰.

## 1. 설치 버전 맞추기

```sh
cat ~/l1sw-private-skills/code-analyzer/VERSION
```

`0.15.12`면 2단계로 간다. 아니면 한 번만 갱신하고 다시 확인한다.

```sh
skillsilent run skill-updater run -- --config ~/l1sw-private-skills/skill-updater/data/config/skill-updater.json --skill code-analyzer --yes
```

그래도 `0.15.12`가 아니면 멈추고 출력된 버전을 알린다.

## 2. 재측정

`HO`에 이 파일의 경로를 넣는다. 스크립트를 새로 쓰지 말고 아래 명령으로 꺼낸다.

```sh
HO=<이 인계서 파일 경로>
T=$(mktemp -d)
sed -n '/^```python$/,/^```$/p' "$HO" | sed '1d;$d' > "$T/recheck.py"
python3 -B "$T/recheck.py"
rm -r "$T"
```

이전 Job(`JOB-20261227-CA-Q9-RECHECK-06`)이 남긴 모듈 위치를 읽으므로 경로를 입력하지 않는다. 모듈은 최대 3개다.

## 3. 사람이 볼 것

출력의 `TABLE:` 파일을 연다. 1번 모듈의 위 5행만 소스와 대조한다. 호출 파일의 해당 줄에 그 호출이 있고, 대상 파일에 그 함수가 있으면 맞는 행이다.

그다음 OpenCode에서 아는 기능 하나로 `<기능 이름> 기능만 분석해줘`를 한 번 요청한다. 0.15.11까지 항상 실패하던 요청이다.

## 4. 회신 (두 줄)

```text
A: (스크립트가 출력한 줄 그대로)
B: 번호 3개
```

| B 순서 | 문항 | 번호 |
|---|---|---|
| 1 | 5행 중 맞는 행 수 | 0~5, 못 봤으면 9 |
| 2 | 관계 표로 파일 관계를 알 수 있나 | 1 바로 · 2 설명이 있으면 · 3 어렵다 · 9 못 봄 |
| 3 | "기능만 분석해줘" 결과 | 1 결과 나옴 · 2 오류 · 3 엉뚱한 결과 · 9 안 해봄 |

코드, 파일 이름, 함수 이름, 표, 화면은 보내지 않는다. `T1:`~`T3:` 줄은 사내에서만 본다.

## 5. A 줄 읽는 법

`CK`는 9개 합의 끝자리다. `0`은 해당 없음이다.

| 순서 | 문항 | 번호 |
|---|---|---|
| 1 | 설치 버전 | 1 0.15.12 이상 · 2 미만 |
| 2 | 이전 기록 | 1 있음 · 2 없음 |
| 3 | 측정한 모듈 수 | 0~3 |
| 4 | 연결된 호출 수 변화 | 1 10% 이상 늘음 · 2 조금 늘음 · 3 같음 · 4 줄음 |
| 5 | 지금 연결률 | 1 20% 미만 · 2 20~39% · 3 40~59% · 4 60% 이상 |
| 6 | 관계 표 행 수 | 1 늘음 · 2 같음 · 3 줄음 |
| 7 | 근거 줄이 원문과 일치 | 1 모두 · 2 90% 이상 · 3 90% 미만 |
| 8 | 0.15.10 규칙 대비 끊은 연결 | 1 0건 · 2 1~5 · 3 6~20 · 4 21건 이상 |
| 9 | C 파일 수 | 1 이전과 같음 · 2 다름(소스가 바뀌었으니 변화량은 참고만) |

모두 0이면 이전 Job의 job-list를 찾지 못한 것이다. `2`로 시작하면 1단계로 돌아간다. `1 2`로 시작하면 이전 기록이 없으니 그대로 회신한다.

## 6. 회신으로 정할 것

| 결과 | 다음 |
|---|---|
| A7이 1 또는 2, B1이 4 이상, B2가 1 또는 2 | Legacy LTE 관계 표를 화면에 넣는 단계로 간다 |
| B1이 3 이하 | 표를 쓰지 않고 틀린 유형부터 확인한다 |
| B2가 3 | 자료는 두고 표 모양부터 바꾼다 |
| A4가 4 | 0.15.12의 회귀로 보고 원인을 찾는다 |
| B3가 2 또는 3 | 기능 한정 분석을 따로 고친다 |

5행 대조는 방향을 정하기 위한 것이며 정확도 보증이 아니다. C++ 호출 관계는 연결률이 낮아 이번 대상이 아니다.

## 7. 확인한 것과 하지 못한 것

- 가짜 소스와 임시 HOME에서 0.15.11 기록 → 0.15.12 재측정, 모듈 누락, 기록 없음, 구버전 정지를 확인했다. 소스와 이전 기록은 바뀌지 않았다.
- NOT_RUN: 사내 실행, 실제 코드의 시간. 모듈마다 10분이 지나면 그 모듈만 실패로 적는다.
- 결과 표는 `~/l1sw-private-skills/code-analyzer/output/lte_relation_01512/`에만 남는다. 파일명과 함수명이 있으므로 밖으로 보내지 않는다.

## 8. 스크립트

```python
"""Measure the same Legacy LTE modules again with the installed code-analyzer. Source is only read."""
import json
import sys
from pathlib import Path

JOB = Path.home() / "l1sw-private-skills/job-list"
OUT = Path.home() / "l1sw-private-skills/code-analyzer/output/lte_relation_01512"


def answer(digits, *more):
    print("A: %s CK=%d" % (" ".join(map(str, digits)), sum(digits) % 10))
    for line in more:
        print(line)
    raise SystemExit(0)


sys.dont_write_bytecode = True
sys.path.insert(0, str(JOB / "scripts"))
try:
    import code_analyzer_q9_recheck_linux_job as job
    script, version = job.analyzer()
except (ImportError, OSError, RuntimeError, ValueError):
    answer([0] * 9, "STOP: job-list")
if tuple(int(x) for x in version.split(".") if x.isdigit()) < (0, 15, 12):
    answer([2] + [0] * 8, "STOP: code-analyzer " + (version or "none"))
try:
    targets = json.loads((JOB / job.DETAIL).read_text(encoding="utf-8"))["targets"]
    before = {t["rank"]: t for t in json.loads((JOB / job.RESULT).read_text(encoding="utf-8"))["tables"]
              if t.get("status") == "PASS"}
except (OSError, ValueError, KeyError, TypeError):
    answer([1, 2] + [0] * 7, "STOP: no previous record")

now, sections, failed = {}, [], []
for t in targets:
    old = before.get(t["rank"])
    if not old:
        continue
    print("measuring", t["rank"], flush=True)
    new, detail, rows = job.measure_table(script, dict(t, manager=old["manager"], place=old["place"]), t["rank"])
    if detail:
        now[t["rank"]] = new
        sections.append((detail, rows))
    else:
        failed.append("T%d: %s" % (t["rank"], new["failure_code"]))
if not now:
    answer([1, 1, 0] + [0] * 6, *failed)

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "LTE_RELATION_TABLE_local_only.md").write_text(job.lte_table.table_markdown(sections), encoding="utf-8")


def total(key, side):
    return sum(side[rank][key] for rank in now)


linked, was = total("linked", now), total("linked", before)
rate = linked / max(total("total_calls", now), 1)
rows, had = total("rows", now), total("rows", before)
match = total("verified", now) / max(rows, 1)
gone = total("removed", now)
answer([1, 1, len(now),
        4 if linked < was else 3 if linked == was else 1 if linked >= was * 1.1 else 2,
        1 if rate < 0.2 else 2 if rate < 0.4 else 3 if rate < 0.6 else 4,
        1 if rows > had else 2 if rows == had else 3,
        0 if not rows else 1 if match == 1 else 2 if match >= 0.9 else 3,
        1 if not gone else 2 if gone <= 5 else 3 if gone <= 20 else 4,
        1 if total("c_files", now) == total("c_files", before) else 2],
       *["T%d: calls %d>%d linked %d>%d rows %d>%d" % (k, before[k]["total_calls"], n["total_calls"], before[k]["linked"],
                                                      n["linked"], before[k]["rows"], n["rows"]) for k, n in now.items()],
       *failed, "TABLE: " + str(OUT / "LTE_RELATION_TABLE_local_only.md"))
```
