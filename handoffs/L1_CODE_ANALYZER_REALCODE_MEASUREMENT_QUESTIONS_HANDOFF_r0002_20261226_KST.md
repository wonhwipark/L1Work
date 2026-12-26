# L1 code-analyzer 0.15.10 실제 코드 측정 질문지 r0002 (숫자 회신)

- 작성: 2026-12-26 KST · Work `L1-WORKSPACE-RAG-20261111-001`
- r0001을 대체한다. 바뀐 것은 대상 버전(0.15.10)과 Q3의 `5` 선택지뿐이다. 분석 동작은 0.15.9와 같고 기존 번호의 뜻은 그대로라서, r0001로 이미 측정했다면 다시 하지 않아도 된다.
- 대상: 사내 Linux LLM(Kimi)과 그 결과를 옮겨 적는 사용자
- 목적: 구조도·클래스도가 **실제 SLTE(C++)와 Legacy LTE(C) 코드에서** 쓸 만한지 숫자로 판정한다. 지금까지의 확인은 전부 합성 코드였다.
- 성격: **읽기 전용 측정.** 소스 수정, 설치·버전 변경, 지식 저장, 게시를 요청하지 않는다. 승인 요청이 아니며 G0-1이나 그림 시험의 PASS를 대신하지 않는다.

## 시작 전 확인 (사용자)

설계 r0002는 실자료를 쓰는 **구조도 시험**에 별도 승인을 요구한다. 이 측정은 설치된 분석 스킬을 평소 용도로 1회 돌리는 것이지만, 대상 코드에 그 실행이 허용되는지 확신이 없으면 **먼저 담당자에게 확인**한다. 허용되지 않으면 B의 `Q1=9`만 회신하고 끝낸다.

## 회신 방법

- 모듈 2개를 고른다. **S** = SLTE C++ 매니저·컨트롤러가 있는 작은 모듈, **L** = Legacy LTE C 모듈. 파일 300개 이하를 권장한다.
- 모듈마다 **두 줄**만 옮겨 적는다. A줄은 스크립트가 출력하고, B줄은 번호를 고른다.
- `0` = 확인 못함. 추측하지 않는다. 선택지에 없으면 `9`.
- **코드, 파일 경로, 함수·클래스 이름, 로그, 화면 캡처는 보내지 않는다.** 숫자만 보낸다.

```
S A: N1=.. N2=.. ... N18=..
S B: Q1=.. Q2=.. ... Q14=..
L A: N1=.. N2=.. ... N18=..
L B: Q1=.. Q2=.. ... Q14=..
```

---

## 1. 실행 (Kimi)

`CA`는 설치된 code-analyzer 폴더, `ROOT`는 분석할 브랜치 최상위, `MOD`는 `ROOT` 기준 모듈 폴더다. 출력은 소스 트리 밖의 새 임시 폴더에만 쓴다. 한 모듈씩 실행한다.

```sh
CA=<설치된 code-analyzer 폴더>
ROOT=<브랜치 최상위>
MOD=<모듈 폴더>
OUT=$(mktemp -d)
cat "$CA/VERSION"
python3 -B "$CA/bin/code-analyzer.py" behavior-doc -- --code-root "$ROOT" --path "$MOD" --output-root "$OUT"
```

실행이 실패하면 고치거나 재설치하지 말고 `Q2`에 번호만 적는다.

## 2. 숫자 출력 (Kimi)

아래를 `measure.py`로 임시 폴더에 저장한 뒤 `python3 -B measure.py "$OUT"`로 실행한다. 표준 라이브러리만 쓰고 파일을 만들지 않는다.

```python
import json, sys
from pathlib import Path

out = Path(sys.argv[1])
facts = json.loads((out / "behavior_facts.json").read_text(encoding="utf-8"))
md = (out / "CODE_BEHAVIOR.md").read_text(encoding="utf-8")
funcs, classes, edges = facts["functions"], facts["classes"], facts["edges"]

leaf = {}
for f in funcs:
    key = f["name"].split("::")[-1]
    leaf[key] = leaf.get(key, 0) + 1
unresolved = [e for e in edges if not e["resolved"]]
ambiguous = [e for e in unresolved if leaf.get(e["to_name"].split("::")[-1], 0) >= 2]

parts = md.split("```mermaid", 1)
diagram = parts[1].split("```", 1)[0] if len(parts) > 1 else ""
lines = [x.strip() for x in diagram.splitlines()]
kind = 1 if "classDiagram" in lines else 2 if "flowchart LR" in lines else 0
tail = parts[1].split("```", 1)[1].split("## 3.", 1)[0] if len(parts) > 1 else ""
omitted = 0
for row in tail.splitlines():
    if "그림에서 제외" in row:
        for word in row.split():
            if word.endswith("건은") and word[:-2].isdigit():
                omitted = int(word[:-2])

values = [
    len(facts["source_files"]),
    len(funcs),
    len(classes),
    sum(1 for c in classes if c["bases"]),
    len(edges),
    sum(1 for e in edges if e["resolved"]),
    len(ambiguous),
    len(unresolved) - len(ambiguous),
    sum(1 for f in funcs if f.get("owner_kind") == "CLASS"),
    sum(1 for f in funcs if f.get("owner_kind") == "QUALIFIED"),
    sum(1 for f in funcs if f.get("owner_kind") == "FILE"),
    kind,
    sum(1 for x in lines if " <|-- " in x),
    sum(1 for x in lines if " --> " in x),
    omitted,
    len(facts["scenarios"]),
    sum(len(s["flow"]) for s in facts["scenarios"]),
    sum(1 for f in funcs if f.get("compile_condition_present")),
]
print("A: " + " ".join("N%d=%d" % (i, v) for i, v in enumerate(values, 1)))

print()
print("--- 아래는 B의 Q7·Q8 대조용. 회신하지 않는다 ---")
for c in [c for c in classes if c["bases"]][:5]:
    print("상속", c["name"], "<-", ",".join(c["bases"]), c["file"], c["line"])
for e in [e for e in edges if e["resolved"] and e["from_name"] != e["to_name"]][:5]:
    print("호출", e["from_name"], "->", e["to_name"], e["from_file"], e["line"])
```

| 번호 | 뜻 |
|---|---|
| N1 | 분석한 파일 수 (300이면 잘렸을 수 있다) |
| N2 · N3 · N4 | 함수 수 · 클래스/구조체 수 · 기반 클래스가 있는 클래스 수 |
| N5 · N6 | 호출 간선 수 · 연결된(resolved) 수 |
| N7 · N8 | 미연결 중 동명 때문에 모호한 수 · 그 밖의 미연결 수 |
| N9 · N10 · N11 | 함수 소속: 클래스 본문 · `A::b` 형태 · 파일 |
| N12 | 그림 종류 (1 클래스도 · 2 파일 흐름도 · 0 없음) |
| N13 · N14 · N15 | 그림의 상속선 · 호출 화살표 · 제외한 호출 수 |
| N16 · N17 · N18 | 시나리오 수 · 흐름 단계 합계 · 전처리 조건이 있는 함수 수 |

간선에는 연결되지 않은 호출 중 메시지·API처럼 보이는 것만 남으므로, N5는 코드의 전체 호출 수가 아니다.

---

## 3. B줄 문항

### 실행

**Q1. 이 측정을 실행해도 됩니까** — `1` 예, 실행함 · `9` 허용 안 됨/담당 확인 필요 · `0` 모름

**Q2. 실행 결과** — `1` 성공 · `2` `TARGET_REQUIRED` · `3` 권한/게이트웨이 거부 · `4` 시간 초과 · `9` 기타 오류

**Q3. 설치된 버전(`VERSION`)** — `5` 0.15.10 · `1` 0.15.9 · `2` 0.15.8 · `3` 0.15.7 · `4` 0.15.4 · `9` 기타

**Q4. 측정에 걸린 시간** — `1` 1분 이내 · `2` 5분 이내 · `3` 30분 이내 · `4` 그 이상

### 정확도 (출력의 대조용 목록을 원문과 비교)

**Q5. 알고 있는 주요 매니저·컨트롤러 클래스가 추출됐습니까** — `1` 모두 · `2` 일부 누락 · `3` 대부분 누락 · `4` 해당 없음(C 모듈)

**Q6. 누락이 있다면 선언 형태** — `1` 매크로가 붙음 · `2` template · `3` 분석 범위 밖 헤더 · `4` 중괄호가 다음 줄 · `5` 누락 없음 · `9` 기타

**Q7. 상속 대조 5건 중 원문과 일치한 수** — `0`~`5` (상속이 5건 미만이면 `확인한 수`를 Q7에, 그 안에서 틀린 게 있으면 `Q9=1`)

**Q8. 호출 대조 5건 중 원문과 일치한 수** — `0`~`5`

**Q9. 원문에 없는 관계가 하나라도 있었습니까** — `1` 있음 · `2` 없음 · `0` 확인 못함

**Q10. 클래스도에 파일 이름이 상자로 나옵니까** — `1` 나옴 · `2` 안 나옴 · `4` 클래스도 아님

### 읽기 편의

**Q11. 그림(Mermaid 원문 또는 렌더 결과)을 처음 본 담당자가 구조를 이해합니까** — `1` 바로 이해 · `2` 설명이 있어야 이해 · `3` 이해 어려움 · `4` 너무 커서 못 읽음 · `5` 그림이 비어 있음

**Q12. 구조 파악에 더 도움이 되는 것** — `1` 그림 · `2` `출발 | 도착 | 관계 | 근거` 표 · `3` 둘 다 필요 · `4` 둘 다 불필요

### 환경 (S·L에서 같으면 S에만 답하고 L은 `0`)

**Q13. 그림 렌더러** — `command -v mmdc` — `1` 있음 · `2` 없음

**Q14. 컴파일러 수준 검증 수단** — `command -v clang`, `compile_commands.json` 존재 확인 — `1` 둘 다 있음 · `2` clang만 · `3` compile_commands.json만 · `4` 둘 다 없음

---

## 4. 끝난 뒤

옮겨 적은 뒤 `"$OUT"`과 `measure.py`를 지운다. 분석 산출물에는 코드 정보가 있으므로 밖으로 보내지 않는다.

## 5. 회신으로 판정할 것

| 조건 | 판정 |
|---|---|
| Q5=1·2이고 Q7·Q8이 4 이상, Q9=2 | 해당 모듈은 관계 표부터 제공 가능 |
| Q9=1 | 그림·표 모두 보류. 어떤 형태에서 틀렸는지 다음 질문으로 좁힌다 |
| N7이 N5의 큰 부분 | 어휘 수준 연결의 한계. 컴파일러 수단(Q14) 검토 |
| Q5=3 | 클래스도 보류. Q6 원인부터 보완 |
| Q11=4·5 | 그림 대신 표, 범위를 매니저 1개로 축소 |
| Q13=2 | 그림 렌더 경로 없음. 표를 기본으로 한다 |

숫자 기준은 이번 1회 측정의 방향 결정용이며 수락 기준이 아니다.
