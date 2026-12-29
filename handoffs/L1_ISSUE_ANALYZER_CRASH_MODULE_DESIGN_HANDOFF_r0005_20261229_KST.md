# Issue Analyzer 사내 SDM·crash 독립 모듈 계약 및 코어 변경 설계

r0005 · 2026-12-29 KST · ISSUE-ANALYZER-20261114-001
업무 GPT, 공개 코어 개발 담당 공용 설계 · **설계 방향 동의, 구현 보류**

**r0005 개정:** r0004에 대한 사내 확인 결과를 반영했다. 이 문서만으로 진행하며 [r0004](L1_ISSUE_ANALYZER_CRASH_MODULE_DESIGN_HANDOFF_r0004_20261229_KST.md) 이하는 이력으로 둔다.

| 바뀐 점 | 내용 |
|---|---|
| SDM 연동 분리 | SDM 변환도 crash provider처럼 업무 GPT가 관리하는 사내 독립 모듈로 분리한다. 심볼, parser 설정, split/KFLT 처리를 모듈이 맡는다(§2, §4.6) |
| SDM 심볼 전달 결함 | 사내에서 v0.11.60의 결함을 발견했고 공개 v0.11.61에서도 같은 결함을 재현했다. 영향, 임시 방법, 수정 설계를 추가했다(§6.4) |
| `job_key` | 도구와 설정의 digest를 포함한다(§4.2) |
| CP Time | 단위와 epoch마다 확인 근거를 요구한다(§5.2) |
| Coverage | 나뉜 trace(split)와 KFLT 구간을 따로 확인한다(§5.3) |
| Core drift | 추가 문서 4개로 확인됐다. v0.11.61 설치 절차를 정했다(§9) |

crash provider의 구조는 유지한다. 두 모듈 모두 Issue Analyzer 전용 사내 독립 provider이며, 기존 그룹 스킬은 참고만 하고 실행할 때 의존하지 않는다.

## 1. 확정 사항과 현재 상태

- 콜스택, 유형, 실패 조건은 crash report에서 읽는다.
- last min trace는 crash 모듈이 SDM으로 추출하고, SDM 모듈이 TXT로 변환한다. 변환 뒤의 추출, 대조, 판정, 보고서는 기존 Issue Analyzer pipeline을 재사용한다.
- SDM 모듈은 crash와 관계없는 일반 SDM 분석에도 쓴다.
- 두 입력은 서로 독립적으로 성공하거나 실패한다. 코어가 산출물을 직접 검증한다.
- 사용자 설명에 따르면 crash의 약 90%는 앞선 L1 시나리오 이슈의 결과다. crash 지점은 증상으로 보고 정상 절차의 첫 이탈부터 근거로 연결한다. 이 비율을 판정값으로 쓰지 않으며, 콜스택으로 담당을 판정하지 않는다.
- **사내 설치 상태:** v0.11.60이 설치되어 있다. v0.11.61 설치를 막은 drift는 추가 문서 4개뿐이며 바뀌거나 빠진 코어 파일은 없다(사용자 확인). 설치 절차는 §9에 있다.
- 코드, 등록, 설치, 배포는 사용자가 보류를 해제한 뒤 시작한다.

기준 원본: [issue-analyzer_v0_11_61_1229.zip](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-skill-updater-0548/issue-analyzer_v0_11_61_1229.zip), 488334 B, SHA-256 `a967f90fe740f756c442a11b57c056955b9b2329648ddcf13d01b5767142498b`. 이 설계에 걸리는 v0.11.60과의 차이는 인용 대조 `evidence_check.py`뿐이다. C5, V9, P15는 v0.11.61 이상이 필요하다.

## 2. 전체 구조와 책임

사내 모듈은 둘이며 코어가 차례로 호출한다. 두 모듈은 서로를 호출하거나 파일을 공유하지 않는다.

| 모듈 | 입력 | 결과 | 코어가 이어서 하는 일 |
|---|---|---|---|
| crash 모듈 · `crash_report` 채널 | crash report, 필요하면 AXF | 유형, 실패 조건과 값, 시각, 대상, 콜스택, 원문 줄 번호 | 원문 대조, 역추적 시작점과 검색어로 사용 |
| crash 모듈 · `last_min_trace` 채널 | SDM을 꺼낼 원본 | 원본 SDM 조각과 해시 | 산출물 검증 후 SDM 모듈에 전달 |
| SDM 모듈 | 사용자 SDM 또는 위 조각, 심볼, manifest | TXT, 사용한 심볼, 시계, split/KFLT를 포함한 coverage | TXT와 선언값 검증 후 기존 분석 단계로 전달 |

1. **S0_CRASH_INTAKE (신규):** 기존 `S1_LOG_PREP` 앞에서 입력을 고정하고 crash 모듈의 채널을 따로 호출한다. 결과와 산출물을 검증한다.
2. **SDM 변환 (기존 단계의 연결부 확장):** 검증된 조각이나 사용자의 SDM을 SDM 모듈에 넘긴다.
3. **기존 단계:** 검증된 TXT로 추출, 지식 조회, 코드 확인, 대조를 진행한다.
4. **결합:** 빌드, 시계, 대상이 맞을 때만 crash 시각을 trace 위에 놓고 앞선 시나리오를 확인한다.
5. **판정과 보고서:** 확보한 채널과 계약 검증 결과에 따라 판정 범위를 정한다.

| 책임 | crash 모듈 | SDM 모듈 | 공개 코어 |
|---|---|---|---|
| crash report와 콜스택 해석 | 담당 | 하지 않음 | 관여하지 않음 |
| 덤프에서 SDM 조각 꺼내기 | 담당 | 하지 않음 | 관여하지 않음 |
| parser 선택과 설정, 심볼과 manifest 전달 | 하지 않음 | 담당 | 사용자가 지정한 경로만 전달 |
| split 순서, KFLT 연결, 시계, coverage | 조각 목록만 제공 | 담당 | 선언값을 TXT와 비교 |
| 사내 형식과 도구 정보 | 자기 폴더에만 둠 | 자기 폴더에만 둠 | 포함하지 않음 |
| 시간 제한, 프로세스 종료, 해시와 경로 검증, 결과 재사용 | 하지 않음 | 하지 않음 | 담당 |
| 로그 분석, 원인, 등급, 담당, 보고서 | 하지 않음 | 하지 않음 | 담당 |

- trace 원본이 이미 `.sdm`이면 crash 모듈을 부르지 않고 SDM 모듈로 바로 넘긴다.
- `--log-input`을 함께 주면 그 로그를 분석에 쓴다. 두 로그를 합치지 않는다.

## 3. 독립성과 갱신 충돌 방지

### 3.1 그룹 스킬 실행 의존성 금지

| ID | 규칙 |
|---|---|
| I1 | 그룹 스킬의 코드를 import하거나 실행하지 않는다. 명령, `skillsilent` 호출, 상대 경로, 심볼릭 링크를 모두 포함한다 |
| I2 | 그룹 스킬의 설정, 캐시, 출력, 환경 변수를 읽지 않는다 |
| I3 | 필요한 기능은 provider 안에 전용으로 구현한다. 참고한 기능, 원본 버전, 바꾼 내용, 사용 승인 여부를 사내 `PROVENANCE.md`에 남긴다 |
| I4 | 심볼 해석기 같은 외부 도구가 꼭 필요하면 이름, 버전, 해시, 위치를 provider 설정에 선언한다. 그룹 스킬 폴더 안의 도구를 가리키지 않는다 |
| I5 | 그룹 스킬이 없거나 바뀐 환경에서도 결과가 같아야 한다 |

이 규칙은 crash 모듈과 SDM 모듈에 모두 적용한다. 기존 기본 변환기 `sdm2-parser`가 그룹 스킬이라면 SDM 모듈은 이를 호출하지 않는다. 필요한 parser는 승인 범위에 따라 모듈 안에 고정한 사본으로 두거나, 그룹 스킬 폴더 밖에 따로 설치하고 I4에 따라 선언한다.

### 3.2 위치와 구성

- provider는 코어 밖의 `IA_PROVIDER_HOME`에 둔다. 기본 위치는 사용자 홈의 `.issue-analyzer/providers/`다. 코어의 `scripts/`나 다른 폴더에는 파일을 추가하지 않는다.
- 진입 파일은 하나이고 나머지 모듈은 전용 하위 폴더에 둔다. `python -I`로 실행되면 옆 파일을 자동으로 import할 수 없으므로 진입 파일이 자기 폴더를 명시해 불러온다.
- 코어는 진입 파일의 해시만 확인한다. provider는 전체 파일의 해시 목록을 갖고, 진입 파일에 그 목록의 해시를 넣는다. 실행할 때마다 목록을 확인하고 다르면 해석하지 않고 종료한다. 이렇게 하면 진입 파일 해시 하나로 전체를 고정할 수 있다.
- crash 모듈과 SDM 모듈은 폴더, 진입 파일, 설정, 해시 목록, 버전을 각각 둔다. 한쪽을 바꾸거나 되돌려도 다른 쪽에 영향이 없어야 한다. 같은 기능이 필요하면 각자 구현한다.
- 두 모듈의 버전, 백업, 배포는 코어와 따로 관리한다.
- 코어의 `data/config/sdm_parser.json`은 SDM 모듈을 등록하지 않은 사용자를 위해 남긴다. 등록한 환경에서는 parser 설정을 SDM 모듈에서만 관리해 두 설정이 어긋나지 않게 한다.

### 3.3 버전 호환

| 상황 | 처리 |
|---|---|
| 코어만 새 버전으로 바뀜 | provider 파일과 `providers.json`을 건드리지 않는다. 설치 후 `describe`로 계약 버전을 확인한다 |
| 계약에 선택 필드 추가 | `ia-crash/1`을 유지한다. 모르는 필드는 무시하고 기록한다 |
| 필수 필드나 의미 변경 | `ia-crash/2`로 올린다. 코어는 직전 버전도 함께 지원한다 |
| crash 모듈과 공통 버전이 없음 | crash 채널만 `PROVIDER_INCOMPATIBLE`로 끄고 기존 로그 분석은 계속한다 |
| SDM 모듈과 공통 버전이 없음 | 기존 `sdm` 방식(v1)으로 호출한다. v1도 안 되면 변환을 멈추고 이유를 표시한다. 다른 parser로 자동 전환하지 않으며, 이미 만든 TXT 입력은 계속 쓸 수 있다 |
| provider만 새 버전으로 바뀜 | 기존 어댑터 등록 절차로 시험한 뒤 바꾼다. 실패하면 이전 등록을 유지한다 |

격리 환경에서 v0.11.60을 v0.11.61로 갱신했을 때 기본 위치의 provider 파일은 바뀌지 않았다. 사내 문서도 코어 폴더에 추가하지 않는다. 문서 하나만 추가돼도 다음 갱신이 막힌다.

## 4. 호출 계약 (r0005 초안)

§4.1~§4.5는 crash 모듈의 `ia-crash/1`, §4.6은 SDM 모듈의 `ia-sdm/2`다.

### 4.1 호출 방식

- 봉투는 기존 `ia-provider/1`을 유지한다. `python -I <진입 파일> ia-provider/1 crash`로 실행하고 stdin과 stdout으로 JSON을 한 건씩 주고받는다. 응답의 `request_sha256`은 받은 원문 바이트의 해시다.
- 응답 JSON은 1 MiB까지다. SDM은 파일로 전달한다.
- 종료 코드 0은 응답을 정상적으로 만들었다는 뜻이다. 해석 실패는 종료 코드 0과 `FAILED`로 알린다.
- `op`는 두 가지다. `describe`는 업무 파일을 읽지 않고 provider 버전, 지원 계약, 채널, 입력 형식, `tool_digest`, `config_digest`를 돌려준다. 코어는 `run`마다 그 앞에 `describe`를 부른다. `run`은 **채널 하나**를 처리한다.
- 채널마다 따로 호출하므로 한쪽이 시간 초과되어도 다른 쪽 결과는 남는다. 호출 한 번의 상한은 기존과 같은 300초다. 넘는 경우의 처리는 §7에서 정한다.

### 4.2 요청

```json
{
  "schema": "ia-crash/1",
  "op": "run",
  "channel": "crash_report",
  "job_key": "<코어가 계산한 SHA-256>",
  "tool_digest": "<describe가 돌려준 값>",
  "config_digest": "<describe가 돌려준 값>",
  "exchange_dir": "<이 작업 전용 폴더의 절대 경로>",
  "inputs": {
    "crash_report": {"path": "<절대 경로>", "size_bytes": 1000, "sha256": "<해시>"},
    "axf": {"path": "<절대 경로>", "size_bytes": 100000, "sha256": "<해시>"}
  },
  "expected": {"branch": "<branch>", "qb": "<아는 경우만, 없으면 null>"}
}
```

- `job_key`는 아래 값을 키 순서가 고정된 JSON으로 만든 뒤 SHA-256으로 계산한다. 하나라도 바뀌면 이전 결과를 쓰지 않는다.

| 구성 | 내용 |
|---|---|
| 계약 | 계약 버전, 채널 |
| 입력 | 입력별 역할, 크기, SHA-256. AXF 포함. 경로는 제외 |
| 기대값 | branch, QB |
| provider | 버전, 진입 파일 해시 |
| `tool_digest` | 결과에 영향을 주는 도구마다 역할, 버전, 실행 파일과 필수 부속 파일의 해시를 모아 정렬한 뒤 계산한 해시 |
| `config_digest` | 결과에 영향을 주는 유효 설정값을 정렬한 뒤 계산한 해시. 기본값도 포함 |

- 설정이 가리키는 파일은 경로가 아니라 내용의 해시로 넣는다. 토큰과 비밀번호, 제한 시간, 로그 위치처럼 결과와 무관하거나 민감한 값은 넣지 않는다.
- 도구나 부속 파일의 해시를 구할 수 없으면 `tool_digest`를 `null`로 돌려준다. 이때 분석은 할 수 있지만 이전 결과를 재사용하지 않는다. `config_digest`도 같다.
- 응답의 두 digest는 요청과 같아야 한다. 실행 도중 도구나 설정이 바뀌면 결과를 거절한다.
- 도구의 실제 이름과 경로는 응답에 넣지 않고 역할로만 표시한다.
- `last_min_trace` 요청은 `inputs`에 `trace_source`를 넣는다. AXF는 crash report만으로 충분하면 생략한다.
- provider는 입력을 바꾸지 않고 `exchange_dir` 안에만 쓴다.

### 4.3 응답: `crash_report`

아래 값은 모두 가상 예시다. **확인할 수 없는 값은 빈 문자열이나 0이 아니라 `null`로 쓴다.**

```json
{
  "schema": "ia-crash/1",
  "job_key": "<요청과 같은 값>",
  "channel": "crash_report",
  "producer": {"name": "example-provider", "version": "1.0", "tool_digest": "<해시>", "config_digest": "<해시>"},
  "status": "PARTIAL",
  "missing": ["frames[2].symbol"],
  "error": null,
  "identity": {
    "qb": {"value": "QB-EXAMPLE", "source": "REPORT", "evidence": "E1"},
    "axf": {
      "sha256": "<AXF 해시>",
      "qb": "QB-EXAMPLE",
      "method": "EMBEDDED_ID",
      "match": "MATCH"
    }
  },
  "clock": {
    "domain": "CP",
    "unit": "ms",
    "ticks_per_second": 1000,
    "epoch": {"kind": "BOOT", "id": "BOOT-1"},
    "wrap_bits": null,
    "basis": {
      "unit": {"source": "FORMAT_SPEC", "ref": "SPEC-EXAMPLE", "evidence": null},
      "epoch": {"source": "REPORT", "ref": null, "evidence": "E7"},
      "wrap_bits": {"source": "NONE", "ref": null, "evidence": null}
    }
  },
  "data": {
    "type": "ASSERT",
    "reason": "assert failed: example_state == READY",
    "time": {"cp_time": "90000", "wall": null, "evidence": "E2"},
    "context": {"core": null, "task": "ExampleTask"},
    "scope": {"cell": "0", "stack": "0"},
    "trigger": {
      "condition": "example_state == READY",
      "values": [{"name": "example_state", "value": "IDLE", "evidence": "E3"}]
    },
    "stack": {"status": "COMPLETE", "reported_depth": 3},
    "frames": [
      {"index": 0, "role": "HANDLER", "resolution": "RESOLVED", "symbol_source": "REPORT",
       "pc": "0x1000", "symbol": "ExampleAssertHandler", "file": "example/assert.c", "line": 10,
       "unknown_reason": null, "evidence": "E4"},
      {"index": 1, "role": "SITE", "resolution": "RESOLVED", "symbol_source": "REPORT",
       "pc": "0x2000", "symbol": "ExampleFunction", "file": "example/path.c", "line": 100,
       "unknown_reason": null, "evidence": "E5"},
      {"index": 2, "role": "UNKNOWN", "resolution": "ADDRESS_ONLY", "symbol_source": null,
       "pc": "0x3000", "symbol": null, "file": null, "line": null,
       "unknown_reason": "NO_SYMBOL", "evidence": "E6"}
    ]
  },
  "evidence": [
    {"id": "E1", "source": "crash_report", "line": 2, "text": "QB: QB-EXAMPLE"},
    {"id": "E2", "source": "crash_report", "line": 5, "text": "CP Time: 90000"},
    {"id": "E3", "source": "crash_report", "line": 12, "text": "example_state=IDLE"},
    {"id": "E4", "source": "crash_report", "line": 20, "text": "#0 0x1000 ExampleAssertHandler example/assert.c:10"},
    {"id": "E5", "source": "crash_report", "line": 21, "text": "#1 0x2000 ExampleFunction example/path.c:100"},
    {"id": "E6", "source": "crash_report", "line": 22, "text": "#2 0x3000"},
    {"id": "E7", "source": "crash_report", "line": 4, "text": "Boot ID: BOOT-1"}
  ],
  "artifacts": []
}
```

### 4.4 응답: `last_min_trace`

crash 모듈은 SDM 조각을 꺼내기만 한다. 순서, 시계, coverage는 SDM 모듈이 확인한다.

```json
{
  "schema": "ia-crash/1",
  "job_key": "<요청과 같은 값>",
  "channel": "last_min_trace",
  "producer": {"name": "example-provider", "version": "1.0", "tool_digest": "<해시>", "config_digest": "<해시>"},
  "status": "COMPLETE",
  "missing": [],
  "error": null,
  "identity": {"qb": {"value": "QB-EXAMPLE", "source": "TRACE", "evidence": null}, "axf": null},
  "segments_expected": 2,
  "evidence": [],
  "artifacts": [
    {"id": "A1", "kind": "TRACE_SPLIT", "sequence_hint": 1, "format": "SDM", "path": "artifacts/split_1.sdm",
     "size_bytes": 5000000, "sha256": "<파일 해시>", "source": {"input": "trace_source", "sha256": "<입력 해시>"}},
    {"id": "A2", "kind": "TRACE_SPLIT", "sequence_hint": 2, "format": "SDM", "path": "artifacts/split_2.sdm",
     "size_bytes": 4000000, "sha256": "<파일 해시>", "source": {"input": "trace_source", "sha256": "<입력 해시>"}},
    {"id": "A3", "kind": "TRACE_KFLT", "sequence_hint": null, "format": "SDM", "path": "artifacts/kflt.sdm",
     "size_bytes": 300000, "sha256": "<파일 해시>", "source": {"input": "trace_source", "sha256": "<입력 해시>"}}
  ]
}
```

- 나뉘지 않은 trace는 `TRACE_SPLIT` 하나로 표현한다. 종류를 모르면 `TRACE_UNKNOWN`으로 둔다.
- `sequence_hint`는 원본에 순번이 기록된 경우에만 쓴다. 파일명에서 추정하지 않는다. 예상 조각 수를 모르면 `segments_expected`는 `null`이다.
- 일부 조각만 꺼냈으면 `PARTIAL`이며 빠진 조각을 `missing`에 적는다.

### 4.5 채널 상태와 오류

| 상태 | 의미 |
|---|---|
| `COMPLETE` | 요청한 결과를 모두 얻음. 내용의 한계는 `coverage` 등에 따로 표시 |
| `PARTIAL` | 일부만 얻음. 빠진 항목을 `missing`에 적음 |
| `FAILED` | 얻지 못함. `error.code`와 `error.retryable` 필수 |
| `NOT_AVAILABLE` | 입력이 없거나 해당 자료가 원래 없음 |

- 오류 코드는 `INPUT_UNSUPPORTED`, `INPUT_CORRUPT`, `ACCESS_DENIED`, `INTEGRITY_FAILED`, `TOOL_FAILED`, `TOOL_TIMEOUT`, `INTERNAL`이다. 재시도할 수 있는 것은 뒤의 셋뿐이다.
- `RUNNING`은 예약만 하고 `ia-crash/1`에서는 받지 않는다. 실측 결과 재개가 필요하면 §7의 절차로 추가한다.
- crash report가 텍스트가 아니면 읽을 수 있는 사본을 `CRASH_REPORT_TEXT` 산출물로 함께 주고 `evidence.source`에 그 `id`를 쓴다.
- `type`은 `WDT`, `ASSERT`, `DATA_ABORT`, `NULL_POINTER`, `OOB`, `PANIC`, `HANG`, `UNKNOWN`으로 시작한다.

### 4.6 SDM 모듈 계약 `ia-sdm/2`

**기존 계약과의 관계.** 코어에는 이미 `sdm` 어댑터(v1)가 있다. 코어를 바꾸지 않고도 SDM 변환을 사내 모듈로 옮길 수 있음을 v0.11.60과 v0.11.61에서 합성 시험으로 확인했다. 다만 v1에는 아래 한계가 있다.

| 항목 | 현재 v1 | `ia-sdm/2` |
|---|---|---|
| 심볼과 manifest | 모듈 자체 설정만 사용. 사용자가 지정한 `--sdm-symbol-path`는 전달되지 않음 | 사용자가 지정한 값과 해시를 요청에 포함 |
| 설정 변경 감지 | 모듈 설정만 바뀌면 이전 TXT를 재사용함. 등록 버전을 올려야 다시 변환 | `tool_digest`와 `config_digest`로 감지 |
| 입력 | SDM 파일 1개 | 조각 여러 개와 KFLT |
| 결과 | TXT 1개 | TXT와 심볼, 시계, coverage 정보 |
| 실패 이유 | 종료 코드만 전달 | 오류 코드와 빠진 항목 |

**전환 규칙**

- 모듈의 진입 파일 하나가 두 방식을 모두 지원한다. 인자로 입력과 출력 경로가 오면 v1, stdin으로 JSON이 오면 v2로 동작한다. 그래서 코어를 먼저 올리든 모듈을 먼저 올리든 변환이 끊기지 않는다.
- 등록 정보에 `contract: "ia-sdm/2"`를 적는다. 현재 두 버전은 이 추가 필드를 무시하고 v1로 호출하는 것을 확인했다. 새 코어는 이 필드와 `describe` 결과가 모두 맞을 때만 v2를 쓴다.
- v1로 동작할 때는 심볼, 시계, coverage 정보를 전달할 수 없으므로 코어는 이를 `UNKNOWN`으로 둔다. 모듈은 조각이 빠졌는데 정상 TXT처럼 돌려주지 않는다.
- 기존 TXT 입력과, 사용자가 한 번만 쓰려고 변환기를 직접 지정하는 방법은 그대로 둔다. SDM 모듈이 실패해도 다른 parser로 자동 전환하지 않는다.

**요청**

```json
{
  "schema": "ia-sdm/2",
  "op": "convert",
  "job_key": "<코어가 계산한 SHA-256>",
  "tool_digest": "<describe가 돌려준 값>",
  "config_digest": "<describe가 돌려준 값>",
  "exchange_dir": "<이 작업 전용 폴더의 절대 경로>",
  "inputs": {
    "segments": [
      {"id": "A1", "kind_hint": "SPLIT", "sequence_hint": 1, "path": "<절대 경로>", "size_bytes": 5000000, "sha256": "<해시>"},
      {"id": "A2", "kind_hint": "SPLIT", "sequence_hint": 2, "path": "<절대 경로>", "size_bytes": 4000000, "sha256": "<해시>"},
      {"id": "A3", "kind_hint": "KFLT", "sequence_hint": null, "path": "<절대 경로>", "size_bytes": 300000, "sha256": "<해시>"}
    ],
    "segments_expected": 2,
    "symbol": {"path": "<절대 경로>", "size_bytes": 100000, "sha256": "<해시>"},
    "manifest": null
  },
  "requested": {"start": null, "end": null, "log_sources": []},
  "expected": {"branch": "<branch>", "qb": "<아는 경우만, 없으면 null>"}
}
```

**응답**

```json
{
  "schema": "ia-sdm/2",
  "job_key": "<요청과 같은 값>",
  "producer": {"name": "example-sdm-module", "version": "1.0", "tool_digest": "<해시>", "config_digest": "<해시>"},
  "status": "COMPLETE",
  "missing": [],
  "error": null,
  "symbol": {"requested": true, "used": true, "origin": "REQUEST", "sha256": "<심볼 해시>", "qb": "QB-EXAMPLE", "match": "MATCH", "method": "EMBEDDED_ID"},
  "manifest": {"requested": false, "used": false, "origin": null, "sha256": null},
  "clock": {
    "domain": "CP",
    "unit": "ms",
    "ticks_per_second": 1000,
    "epoch": {"kind": "BOOT", "id": "BOOT-1"},
    "wrap_bits": null,
    "basis": {
      "unit": {"source": "TRACE_HEADER", "ref": "HEADER-FIELD-EXAMPLE", "evidence": null},
      "epoch": {"source": "TRACE_HEADER", "ref": "HEADER-FIELD-EXAMPLE", "evidence": null},
      "wrap_bits": {"source": "NONE", "ref": null, "evidence": null}
    }
  },
  "coverage": {
    "status": "PARTIAL",
    "requested": {"start": "30000", "end": "90000"},
    "actual": {"start": "30500", "end": "90000"},
    "ends_at_crash": true,
    "gaps": [{"start": "45000", "end": "45200", "reason": "DROPPED"}],
    "dropped_records": 12,
    "log_sources": {"included": ["EXAMPLE_L1"], "excluded": [], "status": "KNOWN"},
    "split": {"expected": 2, "present": 2, "sequence_complete": true},
    "kflt": {"status": "PRESENT", "joined": true},
    "segments": [
      {"id": "A1", "kind": "SPLIT", "sequence": 1, "status": "PRESENT", "start": "30500", "end": "60000", "epoch_id": "BOOT-1", "lines": {"start": 1, "end": 5000}},
      {"id": "A2", "kind": "SPLIT", "sequence": 2, "status": "PRESENT", "start": "60000", "end": "89000", "epoch_id": "BOOT-1", "lines": {"start": 5001, "end": 9000}},
      {"id": "A3", "kind": "KFLT", "sequence": null, "status": "PRESENT", "start": "89000", "end": "90000", "epoch_id": "BOOT-1", "lines": {"start": 9001, "end": 9300}}
    ]
  },
  "artifacts": [{
    "id": "T1", "kind": "LOG_TEXT", "format": "TXT", "encoding": "utf-8", "path": "artifacts/full.txt",
    "size_bytes": 900000, "sha256": "<파일 해시>"
  }]
}
```

- `op`는 `describe`와 `convert`다. 봉투, 시간 제한, 상태와 오류 코드, `job_key`의 구성 원칙은 `ia-crash/1`과 같다. `job_key`의 입력에는 모든 조각, 심볼, manifest의 해시를 넣는다.
- **심볼:** 사용자가 지정한 심볼이 모듈 설정보다 우선한다. `used: true`는 실제 parser에 전달된 경우에만 쓴다. 지정한 심볼을 쓸 수 없으면 무시하지 않고 `SYMBOL_UNSUPPORTED`나 `SYMBOL_NOT_FOUND`로 실패한다. 두 코드는 재시도하지 않는다.
- **심볼 불일치:** QB가 다르면 변환하지 않고 `BUILD_MISMATCH`로 실패한다. QB를 읽지 못하면 변환은 하되 `match: "UNKNOWN"`으로 두고 심볼로 해석된 값은 원인 확정에 쓰지 않는다. 판정 기준은 §5.1과 같다.
- **parser 설정:** parser의 종류, 인자 이름, 부속 파일, 운영체제별 차이는 모듈 안에서만 관리한다. 영향을 주는 값은 모두 `config_digest`에 들어간다.
- **결과 TXT:** 하나만 만든다. 조각의 순서대로 이어 쓰고 조각마다 줄 범위를 `lines`에 적는다. 경계 표시를 위해 원문에 없는 줄을 넣지 않는다.
- 사용자 SDM이 하나면 `segments`도 하나다. 폴더를 받았을 때 조각을 자동으로 묶는 것은 같은 trace라는 기록이 있을 때만 하며, 이름이 비슷하다는 이유로 묶지 않는다.

## 5. 추가 계약

### 5.1 AXF/QB 검증

이 문서에서 AXF는 심볼을 담은 실행 이미지, QB는 빌드 식별자를 뜻한다. QB의 정확한 의미와 형식은 사내에서 확인한다(§10 U1).

| `match` | 조건 | 처리 |
|---|---|---|
| `MATCH` | AXF 안의 식별자나 승인된 빌드 기록으로 확인한 QB가 crash report의 QB와 일치 | AXF로 얻은 심볼과 코드 위치 사용 |
| `MISMATCH` | 두 식별자를 모두 읽었고 서로 다름 | AXF로 얻은 심볼, 파일, 줄을 모두 버림. 주소는 보존하고 이유를 `AXF_MISMATCH`로 표시 |
| `UNKNOWN` | 한쪽이라도 읽지 못함 | 검색 힌트로만 사용. 코드 위치 확정과 원인 확정 금지 |

- `method`는 `EMBEDDED_ID`, `BUILD_RECORD`, `NAME_ONLY`, `NONE` 중 하나다. `BUILD_RECORD`는 승인된 빌드 기록에서 QB와 AXF 해시의 연결을 확인한 경우다. 파일명이나 폴더명만 같은 `NAME_ONLY`는 항상 `UNKNOWN`이다.
- crash report에 이미 심볼이 있으면 `symbol_source`를 `REPORT`로 쓴다. provider가 AXF로 해석하면 `AXF`로 쓴다. 두 결과가 다르면 report 값을 바꾸지 않고 차이를 `missing`에 남긴다.
- AXF가 없어도 crash report 해석은 가능해야 한다. 이때 `identity.axf`는 `null`이다.
- crash report, trace, 분석 대상 소스의 QB를 함께 비교한다. 다르면 결합하지 않고, 하나라도 모르면 원인을 확정하지 않는다.
- SDM 변환에 쓰는 심볼도 같은 기준으로 SDM 모듈이 확인한다(§4.6).

### 5.2 CP Time 단위와 epoch

epoch는 시각 값이 시작되는 기준점이다. crash 뒤 재부팅하면 같은 CP Time 값이라도 다른 시점을 뜻할 수 있다.

| 필드 | 규칙 |
|---|---|
| 시각 값 | 원래 값을 십진 문자열로 보존한다. 소수로 반올림하지 않는다 |
| `domain` | `CP`, `WALL`, `UNKNOWN`. 서로 다른 종류를 직접 비교하지 않는다 |
| `unit` | `ns`, `us`, `ms`, `s`, `tick`, `UNKNOWN`. `tick`이면 `ticks_per_second`가 필수다 |
| `epoch.kind` | `BOOT`, `CP_RESET`, `ABSOLUTE`, `UNKNOWN` |
| `epoch.id` | 같은 부팅이나 reset 구간을 구분하는 값. 확인할 수 없으면 `null` |
| `wrap_bits` | 카운터가 되돌아가는 비트 수. 모르면 `null` |
| `basis` | `unit`, `epoch`, `wrap_bits` 각각을 무엇으로 확인했는지. `tick`이면 `ticks_per_second`의 근거도 `unit`에 포함한다 |

| `basis.source` | 의미 | 인정 조건 |
|---|---|---|
| `REPORT` | crash report 원문에 적혀 있음 | `evidence` 필수 |
| `TRACE_HEADER` | trace의 머리말이나 메타데이터 | 필드 이름을 `ref`에 적음 |
| `FORMAT_SPEC` | 승인된 형식 명세 | 문서 식별자와 버전을 `ref`에 적음. 외부 회신에는 유무만 적음 |
| `TOOL_OUTPUT` | 도구가 단위나 기준점을 명시해 출력 | 도구가 `tool_digest`에 포함돼 있어야 함 |
| `CALIBRATION` | 두 자료에 같이 나타난 사건으로 맞춤 | 서로 다른 사건 2개 이상. 각 사건의 양쪽 시각을 `anchors`에 적음 |
| `NONE` | 근거 없음 | 해당 값은 `UNKNOWN` 또는 `null` |


- 단위 변환이 가능하고 `epoch.id`가 같을 때만 `ALIGNED`로 결합한다. 서로 다르면 `UNALIGNED`, 하나라도 모르면 `UNKNOWN`이다. `UNKNOWN`과 `UNALIGNED`에서는 전후 관계로 원인을 확정하지 않는다.
- 단위를 숫자의 크기나 자릿수로 추정하지 않는다. 관행이나 이전 분석에서 썼다는 이유도 근거로 인정하지 않는다.
- `basis`가 없거나 `NONE`인데 단위나 epoch 값이 채워져 있으면 코어가 그 값을 `UNKNOWN`으로 낮춘다.
- SDM 원본과 변환된 TXT의 CP Time 표시 단위가 다를 수 있다. TXT의 단위도 근거가 확인돼야 crash 시각과 결합한다.
- `CALIBRATION`은 단위와 시각 차이를 함께 맞춘 결과다. 맞춤에 쓴 사건을 원인 순서의 증거로 다시 쓰지 않는다.
- 시각이 줄었을 때는 `wrap_bits`를 알고 한 번 되돌아간 것으로 설명될 때만 보정한다. 그 밖에는 reset 또는 순서 불명으로 표시한다.
- crash 시각이 trace 범위를 벗어나면 가장 가까운 줄에 임의로 붙이지 않는다. 허용 오차는 실측 전까지 정하지 않는다.

### 5.3 Coverage

SDM 모듈이 선언하고 코어가 TXT와 비교한다.

| 필드 | 의미 |
|---|---|
| `requested`, `actual` | 요청한 구간과 실제로 얻은 구간. 시계는 같은 응답의 `clock`을 따른다 |
| `gaps`, `dropped_records` | 중간에 빠진 구간과 유실된 기록 수. 모르면 `null` |
| `ends_at_crash` | trace가 crash 시점까지 이어지는지. `true`, `false`, `null` |
| `log_sources` | 추출에 포함하거나 제외한 로그 종류 |
| `status` | `FULL`은 전체 구간, 유실 없음, 포함된 로그 종류가 모두 확인된 경우다. 일부가 빠지면 `PARTIAL`, 확인할 수 없으면 `UNKNOWN` |

**split과 KFLT**

split은 하나의 trace가 여러 조각으로 나뉜 것, KFLT는 crash 부근을 따로 담은 fault 구간으로 읽었다. 정확한 의미와 형식은 사내에서 확인한다(§10 U5).

| 필드 | 규칙 |
|---|---|
| `segments` | 조각마다 종류(`SPLIT`, `KFLT`, `UNKNOWN`), 순번, 시작과 끝, epoch, TXT의 줄 범위를 적는다. 상태는 `PRESENT`, `MISSING`, `CORRUPT`, `UNKNOWN`이다 |
| `split` | 예상 조각 수, 확보한 조각 수, 순번이 이어지는지. 예상 수를 모르면 `null` |
| `kflt.status` | `PRESENT`, `ABSENT`, `UNKNOWN`. 원래 없는 것과 찾지 못한 것을 구분한다 |
| `kflt.joined` | 마지막 일반 조각과 KFLT 사이에 빈 구간이 없는지. 모르면 `null` |

- 순번이 빠지거나 손상된 조각은 `gaps`에도 넣는다. 파일 이름의 순서만으로 이어졌다고 판단하지 않고 시각과 epoch를 함께 확인한다.
- 예상 조각 수를 모르거나 `kflt.status`가 `UNKNOWN`이면 전체 `status`를 `FULL`로 쓰지 않는다.
- `kflt.status`가 `ABSENT`여도 일반 조각이 crash까지 이어지면 `FULL`이 될 수 있다. KFLT만 있으면 그 구간만 확보한 것으로 본다.
- `kflt.joined`가 `false`이거나 `null`이면 그 사이의 이벤트가 없었다고 판정하지 않고, 앞뒤 순서를 원인 근거로 쓰지 않는다.
- 조각이 겹치면 원문을 지우지 않는다. 같은 원본 기록으로 확인된 줄만 한 번으로 세며, 확인할 수 없으면 반복 이상의 근거로 쓰지 않는다.
- crash 뒤 재부팅한 구간은 epoch가 다르므로 crash 이전 조각과 이어 붙이지 않는다.
- 조각을 이어 붙이는 일은 SDM 모듈이 한다. crash 모듈과 코어는 조각을 합치지 않는다.

**판정 규칙**

- CNF 누락처럼 **"없다"를 근거로 한 판정**은 해당 시간과 로그 종류가 빠짐없이 확보된 구간에서만 한다. 그 밖에는 "관측되지 않음"으로 표시한다.
- 유실 구간 안이나 경계에서 시작된 이상은 최초 이탈로 확정하지 않는다.
- 진행 중이던 시나리오의 시작이 trace보다 앞이면 `TRACE_WINDOW_INSUFFICIENT`를 남기고 더 긴 로그를 요청한다. 마지막 1분 안의 첫 이상을 최초 원인으로 단정하지 않는다.
- 파일을 얻었다는 `COMPLETE`와 구간이 완전하다는 `FULL`을 구분한다. 기존 로그 추출에서 걸러진 줄도 "없음"의 근거로 쓰지 않는다.
- 코어는 변환된 TXT의 처음과 마지막 CP Time을 선언값과 비교한다. 다르면 `coverage`를 `UNKNOWN`으로 낮춘다.

### 5.4 확인할 수 없는 프레임

| `resolution` | 채워지는 값 | 사용 범위 |
|---|---|---|
| `RESOLVED` | 심볼, 파일, 줄 | 빌드가 일치하면 코드 위치로 사용 |
| `SYMBOL_ONLY` | 심볼 | 코드 검색. 줄 위치는 확정하지 않음 |
| `ADDRESS_ONLY` | 주소 | 표시만 함 |
| `UNKNOWN` | 없음 | 자리만 유지 |

- 확인하지 못한 프레임도 삭제하거나 건너뛰지 않고 원래 `index`를 유지한다. 앞뒤 프레임이 직접 호출 관계라고 추정하지 않는다.
- `RESOLVED`가 아니면 `unknown_reason`이 필수다. 값은 `NO_SYMBOL`, `AXF_MISSING`, `AXF_MISMATCH`, `ADDRESS_OUT_OF_RANGE`, `STACK_CORRUPT`, `NOT_IN_REPORT`, `UNKNOWN`이다.
- `role`은 `HANDLER`, `SITE`, `CALLER`, `UNKNOWN`이다. 핸들러와 첫 확인 프레임 사이에 확인하지 못한 프레임이 있으면 그 프레임을 `SITE`로 단정하지 않는다.
- `stack.status`는 `COMPLETE`, `TRUNCATED`, `CORRUPT`, `UNKNOWN`이다. 원문의 전체 깊이를 알면 `reported_depth`에 쓰고 모르면 `null`로 둔다.
- 확인하지 못한 프레임만으로 외부 책임이나 L1 책임을 판정하지 않는다. 모든 프레임을 확인하지 못해도 trace가 있으면 시나리오 분석은 계속한다.

## 6. 코어 처리 규칙과 변경안

### 6.1 부분 성공

| crash report | trace | 진행 | 판정 범위 |
|---|---|---|---|
| 사용 가능 | 사용 가능 | 시나리오 역추적 전체 | QB와 시계가 맞고 필요한 구간이 확보되면 기존 근거 규칙에 따라 확정 가능 |
| 사용 가능 | 없음 | crash 요약과 관련 코드 확인 | 시나리오 원인은 미확인. 필요한 로그 요청 |
| 없음 | 사용 가능 | 기존 로그 분석. 로그의 crash 줄을 시작점으로 사용 | 실패 조건을 확인할 수 없으면 후보까지 |
| 없음 | 없음 | 사용자 로그가 있으면 기존 분석, 없으면 입력 요청 | 기존과 동일 |

- 한 채널의 실패로 다른 채널의 검증된 결과를 버리지 않는다. 다시 할 때는 실패한 채널만 호출한다.
- SDM 변환만 실패하면 crash 모듈을 다시 부르지 않고 기존 `convert-log`로 SDM 모듈만 다시 부른다.
- 코어는 `crash_state.json`에 채널별 결과, 오류, 시도 횟수, 검증된 해시를 원자적으로 저장한다.
- 보고서 첫 부분에 사용한 채널, 빠진 항목, QB, 시계, coverage 상태를 표시한다.

### 6.2 산출물과 계약 검증

| ID | 검사 | 실패 시 |
|---|---|---|
| V1 | `job_key`, 입력 해시, `tool_digest`, `config_digest`가 현재 작업과 같음 | 채널 거절 |
| V2 | 경로가 `exchange_dir` 안의 상대 경로이며 `..`, 심볼릭 링크, 정션이 아님 | 산출물 거절 |
| V3 | 임시 파일명이 아니고 `kind`와 `format`이 허용 목록에 있음 | 산출물 거절 |
| V4 | 비어 있지 않고 크기 상한 이내. 상한은 실측 후 정함 | 산출물 거절 |
| V5 | 코어가 계산한 크기와 SHA-256이 같고 계산 중 바뀌지 않음 | 산출물 거절 |
| V6 | QB와 AXF 판정이 §5.1을 따름 | 심볼 제외, 결합 또는 확정 금지 |
| V7 | SDM 변환이 기록한 모든 조각의 입력 해시가 V5와 같음 | 변환 결과 사용 금지 |
| V8 | 변환된 TXT가 기존 인코딩, 크기, 완료 표식, 변경 검사를 통과 | 변환만 재시도 |
| V9 | crash report 인용이 원문이나 텍스트 사본의 해당 줄과 같음 | 그 근거와 값 제외 |
| V10 | 단위, epoch, 근거, 시각 범위가 §5.2를 따름 | 결합하지 않음 |
| V11 | coverage, split, KFLT 선언이 필수 필드를 갖추고 서로 맞으며 변환된 TXT와도 맞음 | `UNKNOWN`으로 낮춤 |
| V12 | 프레임의 `index`가 빠짐없고 `resolution`과 값이 서로 맞음 | 맞지 않는 프레임을 `UNKNOWN`으로 처리 |
| V13 | SDM 모듈이 보고한 심볼과 manifest의 해시가 요청과 같고, 지정한 심볼이 실제 사용됨 | 변환 결과 사용 금지 |

산출물이 거절돼도 다른 채널은 계속 쓴다. 같은 파일로 자동 재시도하지 않는다. 해시는 파일이 바뀌지 않았음을 확인할 뿐 내용이 맞다는 증거가 아니다. `exchange_dir`에는 업무 자료가 들어가므로 기존 실행 폴더의 접근 권한과 보관 규칙을 따른다.

### 6.3 코어 변경안 (구현 보류)

| 작업 | 대상 (`scripts/`) | 변경 |
|---|---|---|
| C0 역추적 결함 | `ia_diff.py`, `ia_log_anchor.py`, `ia_pipeline.py` | 상관 키 절차의 `NameError` 수정, crash에 가까운 회차부터 확인, 시나리오 단위 문맥, 로그 끝부분 검사 |
| C1 provider 호출 | `site_providers.py`, `adapter_config.py`, `adapter_intent.py` | `crash` 종류, `describe` 버전 확인, 응답 형식 검사, 시간 초과 시 하위 프로세스까지 종료 |
| C2 채널 상태와 검증 | 신규 `ia_crash.py` | `job_key`, `crash_state.json`, 부분 성공, V1~V7, V9~V12 |
| C3 입력과 단계 | `ia_pipeline.py`, `skillsilent/policy.json`, `skillsilent/contract.json` | `--crash-report`, `--crash-axf`, `--crash-source`, `S0_CRASH_INTAKE`, `--crash-retry <채널>`, `--crash-unavailable` |
| C4 SDM 연결 | `ia_pipeline.py`, `ia_conversion.py` | 검증된 SDM 조각을 SDM 모듈에 전달, TXT와 선언값 검증, 변환 실패 시 crash report만으로 진행 |
| C5 근거와 판정 | `evidence_check.py`, `ia_diff.py`, `ia_pipeline.py`, `ia_render.py` | crash report 인용 대조, 시계와 coverage에 따른 판정 제한, 첫 이탈 기준 담당 판정, 보고서 표시 |
| C6 시험과 문서 | `tests/`, `examples/`, `PROVIDERS.md` | 모의 provider, §8 시험, 연결 안내 |
| C7 심볼 전달 결함 | `ia_conversion.py`, `ia_pipeline.py` | §6.4. SDM 모듈을 쓰지 않는 환경에서도 지정한 심볼이 조용히 무시되지 않게 함 |
| C8 SDM 모듈 연결 | `site_providers.py`, `adapter_config.py`, `ia_conversion.py`, `PROVIDERS.md` | `ia-sdm/2` 호출과 `describe`, 심볼·manifest·조각 전달, 재사용 조건 보강, v1 호환 유지 |

기존 `ia_conversion.py`의 파일 지문, 원자적 저장, 하위 프로세스 종료, 결과 재사용을 재사용한다. 기존 `sdm`(v1), `knowledge`, `trace` 계약과 등급 체계, 과거 보고서 읽기는 바꾸지 않는다. SDM 모듈을 등록하지 않은 환경에서는 기존 SDM 변환기 선택을 그대로 쓴다.

| v0.11.61에서 확인한 동작 | 반영 |
|---|---|
| JSON 어댑터가 시간 초과되면 진입 프로그램만 종료되고 하위 프로그램은 계속 실행됨 | C1 |
| 진입 파일이 아닌 provider 파일이 바뀌어도 코어가 감지하지 못함 | §3.2의 해시 목록 |
| `convert.py` 방식의 SDM 변환에 심볼 경로가 전달되지 않음. v0.11.60도 같음 | C7 |
| SDM 어댑터의 자체 설정만 바꾸면 이전 TXT를 재사용함. 등록 버전을 올리면 다시 변환함 | C8, 구현 전에는 등록 버전 변경 |
| 조각 여러 개가 든 폴더는 `AMBIGUOUS_FOLDER`로 멈춤 | C4, C8 |
| 로그의 CP Time은 단위와 epoch 정보 없이 문자열로 읽힘 | C5 |
| 로그 앞 120,000줄만 검사하고 실패 줄은 앞에서 30개만 보관함 | C0 |
| 상관 키가 있는 절차 대조가 `NameError`로 종료되고 첫 회차만 확인함. v0.11.60도 같음 | C0 |

### 6.4 SDM 심볼 전달 결함 (v0.11.60, v0.11.61 공통)

사내 보고를 받아 모의 `convert.py`로 두 버전을 각각 실행해 확인했다.

| 확인한 동작 | 영향 |
|---|---|
| `--sdm-symbol-path`는 설정과 상태 파일까지 저장되지만 `convert.py`에는 `--input`, `--output`만 전달됨 | 변환기가 심볼 없이, 또는 자체 기본 심볼로 변환할 수 있음 |
| 경고 없이 `SDM_CONVERSION_COMPLETE`로 끝나고 상태 파일에는 심볼 경로가 남음 | 상태 파일을 심볼 사용의 증거로 볼 수 없음 |
| 없는 심볼 파일을 지정해도 성공함 | 입력 오류를 알 수 없음 |
| 심볼을 바꿔도 이전 변환 결과를 재사용함 | 다른 빌드의 해석 결과가 남을 수 있음 |
| `--sdm-manifest-path`도 같은 경로에서 전달되지 않음 | manifest를 지정한 경우 같은 문제가 생김 |

원인은 `ia_conversion.py`의 `build_converter_command`가 심볼과 manifest를 `sdm_to_text.ps1` 방식에만 붙이기 때문이다. `DMConsole`과 `sdm_to_text.ps1` 방식에서는 심볼이 전달된다. 사내 `convert.py`가 심볼을 어떻게 처리하는지는 확인하지 못했다.

**해결 방향**

| 구분 | 방법 | 코어 변경 |
|---|---|---|
| 지금 할 수 있는 확인 | 승인된 절차로 `convert.py`에 심볼을 직접 지정해 TXT를 만들고 `--log-input`으로 넣는다. 심볼과 TXT의 해시, 변환기 버전, QB를 기록한다 | 없음 |
| 근본 해결 | SDM 모듈이 심볼을 parser에 전달한다. v1로 먼저 연결하고, 심볼이나 설정을 바꿀 때마다 모듈의 등록 버전을 올린다 | 없음 |
| 이후 | `ia-sdm/2`로 사용자가 지정한 심볼, 해시, 실제 사용 여부까지 확인한다 | C8 |

심볼이 중요한 기존 분석은 사용한 심볼을 확인할 때까지 해당 해석을 미확인으로 둔다.

**공개 코어 수정 (C7).** SDM 모듈을 쓰지 않는 환경을 위한 최소 수정이다.

1. 사용자가 심볼이나 manifest를 지정했는데 전달할 수 없는 변환 방식이면 변환 전에 `SDM_SYMBOL_UNSUPPORTED`로 멈춘다. 인자 이름을 추측하지 않는다. v1로 연결한 SDM 모듈도 여기에 포함되므로 v1에서는 심볼을 명령이 아니라 모듈 설정에 지정한다.
2. 지정한 파일이 없으면 변환 전에 멈춘다.
3. 상태 파일에 지정한 값과 실제 전달 여부를 따로 기록한다.
4. 재사용 조건에 심볼과 manifest의 해시를 넣는다. 이전 상태 파일에 이 값이 없고 심볼이 지정돼 있으면 다시 변환한다.
5. 심볼을 지정하지 않은 기존 사용법은 결과가 바뀌지 않아야 한다.

사내 `convert.py`의 심볼 인자 이름은 SDM 모듈 안에만 두며 공개 코어에 넣지 않는다.

## 7. 300초 초과와 재개: 실측 후 확정

r0003의 `RUNNING` 재개, 호출 12회, 누적 30분은 확정안에서 뺐다. 실측 전에는 시간 초과를 해당 채널의 `TOOL_TIMEOUT`으로 기록하고 다른 채널로 계속한다. 다시 할 때는 그 채널을 처음부터 실행한다.

**실측 항목**

| 구분 | 측정값 |
|---|---|
| 단계별 시간 | crash report 해석, AXF 읽기와 심볼 해석, SDM 추출, 산출물 해시, SDM 변환 |
| 크기 | crash report, AXF, trace 원본, SDM, 변환된 TXT의 크기와 줄 수 |
| 환경 | Windows 또는 Linux, 로컬 또는 네트워크 저장소, 첫 실행과 반복 실행 |
| 중단 동작 | 하위 프로세스가 남는지, 임시 파일이 남는지, 중간부터 이어 할 수 있는지 |

가능하면 크기가 다른 사례 10건 이상을 쓰고 가장 큰 사례를 포함한다. 건수가 적으면 실제 건수를 적는다. provider가 아직 없으므로 지금은 기존 도구를 따로 실행해 단계별 시간만 잰다.

| 방식 | 선택 조건 (제안) |
|---|---|
| R1 한 번에 처리 | 가장 오래 걸린 사례에 여유 50%를 더해도 300초 이내 |
| R2 미리 추출한 SDM 입력 | R1을 만족하지 못하지만 추출을 분석 전에 따로 할 수 있음. 기존 `.sdm` 입력 경로를 재사용 |
| R3 이어서 처리 | R1과 R2가 모두 어렵고 도구가 중간 재개나 분리 실행을 지원함 |

단순한 R1과 R2를 먼저 검토한다. R3가 필요할 때만 재개 상태, 중복 실행 방지, 전체 한도, 취소를 계약에 추가한다. 최종 방식은 실측 결과로 사용자와 정한다.

## 8. 시험 기준

모의 자료로 시험한다. 현재는 모두 NOT_RUN이다. R3를 선택하면 재개 시험을 추가한다.

| ID | 입력 → 기대 결과 |
|---|---|
| P01 | crash 입력 없음 → 기존 회귀와 출력 동일 |
| P02 | 두 채널 성공 → 최초 이탈과 crash 지점을 구분해 표시 |
| P03 | crash report만 성공 → 분석 완료, 시나리오 원인은 미확인 |
| P04 | trace만 성공 → 기존 로그 분석 완주, 빠진 채널 표시 |
| P05 | 두 채널 실패 → 사용자 로그가 있으면 기존 분석 |
| P06 | 한 채널 시간 초과 → 하위 프로세스 0개, 다른 채널 결과 유지, 그 채널만 재시도 |
| P07 | 산출물 해시·크기 불일치, 잘못된 경로, 링크, 임시 이름, 빈 파일, 다른 작업의 결과 → 모두 거절 |
| P08 | 검증 후 SDM 변경 → 사용 차단 |
| P09 | SDM 변환 실패 후 재시도 → crash 모듈 추가 호출 0회 |
| P10 | 그룹 스킬이 없는 격리 환경 → provider 결과 동일 |
| P11 | 코어를 현재 버전에서 다음 버전으로 갱신 → provider 파일 변경 0건, `describe`와 계약 시험 통과 |
| P12 | 지원하지 않는 계약 버전 → crash 채널만 꺼지고 기존 분석 정상 |
| P13 | provider 하위 파일 변조 → 실행 거절 |
| P14 | AXF `MISMATCH`, `UNKNOWN`, 이름만 일치 → 잘못된 코드 위치 확정 0건 |
| P15 | crash report에 없는 인용 → 해당 근거와 값 제외 |
| P16 | 단위 다름, 단위 모름, epoch 다름, 되돌아감, reset → 규칙대로 결합하거나 거절 |
| P17 | 유실 구간의 CNF 누락 → "관측되지 않음", 원인 확정 0건 |
| P18 | 시나리오 시작이 trace보다 앞 → `TRACE_WINDOW_INSUFFICIENT` |
| P19 | 일부 또는 전체 프레임 미확인, 손상된 스택 → 위치 유지, 추정 0건, trace 분석 계속 |
| P20 | 같은 절차가 정상 후 crash 직전에 누락, 상관 키 포함 → 마지막 회차의 이탈 검출 |
| P21 | crash 줄이 120,000줄 뒤에 있음 → 검출 |
| P22 | 다른 모듈에서 ASSERT, 첫 이탈은 L1 → L1 분석 계속 |
| P23 | SDM 모듈에 심볼 지정 → parser가 실제로 받은 심볼 해시가 요청과 같음 |
| P24 | 지원하지 않는 변환기, 없는 심볼 파일 → 변환 전에 중단 |
| P25 | 심볼 또는 manifest 변경 → 이전 TXT 재사용 0건 |
| P26 | 도구, 부속 파일, 설정값 변경 → 새 `job_key`. 경로나 제한 시간만 변경 → 같은 `job_key` |
| P27 | digest가 `null` → 분석 가능, 재사용 0건 |
| P28 | CP Time 근거 없음, 사건 1개로 맞춤 → `UNKNOWN`, 결합 0건 |
| P29 | 조각 누락, 순번 불명, 겹침, 다른 epoch → 규칙대로 표시, 잘못된 누락·반복 판정 0건 |
| P30 | KFLT 없음, 찾지 못함, 앞 구간과 끊김 → 세 경우를 구분하고 끊긴 구간의 원인 확정 0건 |
| P31 | SDM 모듈을 기존 코어(v1)와 새 코어(v2)에 각각 연결 → 같은 입력에서 TXT 동일 |
| P32 | 코어만 갱신, 모듈만 갱신, 모듈만 되돌림 → 변환 유지, 다른 모듈 파일 변경 0건 |
| P33 | SDM 모듈 실패 또는 계약 불일치 → 다른 parser로 전환 0건, 기존 TXT 입력은 정상 |
| P34 | SDM 모듈 미등록 → 기존 변환과 출력 동일 |

## 9. 진행 순서

| 단계 | 담당 | 완료 조건 | 상태 |
|---|---|---|---|
| D1 계약 검토 | 업무 GPT | r0005에서 추가한 항목의 ACCEPT 또는 CHANGE, §10 답 | 다음 단계 |
| D2 v0.11.61 설치 | 사내 실행자 | 아래 절차로 문서 4개를 옮기고 설치 확인 | 다음 단계 |
| D3 실측 | 사내 실행자 | §7 측정값 | 미착수 |
| D4 계약 확정 | 설계 담당, 사용자 | D1과 D3 반영, R1~R3 중 하나 선택 | 대기 |
| 구현 1 | 공개 코어 담당 | C0, C7과 관련 시험. crash 계약과 별개로 진행 가능 | **보류** |
| 구현 2 | 사내 모듈 담당 | SDM 모듈 v1 연결. I1~I5, 심볼 전달, 단독 실행 시험. 코어 변경 없이 가능 | **보류** |
| 구현 3 | 공개 코어 담당 | C8과 SDM 관련 시험 | **보류** |
| 구현 4 | 공개 코어 담당 | C1~C6과 나머지 §8 시험 | **보류** |
| 구현 5 | 사내 모듈 담당 | SDM 모듈 v2, crash 모듈. I1~I5, 계약 시험 | **보류** |
| 통합 | 업무 GPT | 원인이 확인된 과거 crash로 비교. 시나리오 원인 3건 이상, 그 외 1건 이상 | **보류** |

SDM 모듈을 crash 모듈보다 먼저 만들 것을 권한다. 심볼 문제를 먼저 해결하고 일반 SDM 분석에도 바로 쓸 수 있기 때문이다. 되돌릴 때는 해당 모듈의 등록만 해제하거나 이전 버전으로 바꾼다. 되돌린 뒤에는 기존 TXT를 재사용하지 않고 다시 변환한다.

**D2 v0.11.61 설치 절차.** 원인은 추가 문서 4개다. 설치기는 배포 목록에 없는 파일이 하나라도 있으면 멈춘다. 격리 환경에서 문서 4개를 추가해 같은 오류를 재현했고, 아래 순서로 v0.11.61이 설치되는 것을 확인했다.

1. 문서 4개를 코어 폴더 밖으로 옮긴다. 사용자 홈의 `issue-analyzer-local-docs/`를 권장하며 원래 하위 경로와 파일 해시를 기록한다. 삭제하지 않는다.
2. 아래 스크립트를 다시 실행한다. 버전만 나오고 다른 줄이 없어야 한다.
3. 압축을 푼 v0.11.61 폴더에서 `python install.py --check-only`를 실행해 `PREFLIGHT_PASS`를 확인한다. 다르면 멈추고 오류를 회신한다.
4. 현재 설치 폴더를 백업한 뒤 승인된 기존 설치 방법으로 설치한다. 실행 중인 분석이 없을 때 진행한다.
5. 버전이 `0.11.61`인지, 스크립트에 다른 줄이 없는지, 기존 설정과 보고서가 남아 있는지 확인한다. 옮긴 문서는 코어 폴더로 되돌리지 않는다.

옮긴 문서를 참조하던 사내 지침이 있으면 새 위치로 바꾼다. `PACKAGE_CONTENTS.sha256` 재생성과 강제 설치는 하지 않는다. v0.11.61에도 심볼 전달 결함이 남아 있으므로 설치 후에도 §6.4의 임시 방법을 쓴다.

**확인 스크립트 (읽기 전용).** 설치 경로가 다르면 `r`만 바꾼다.

```python
import hashlib,pathlib
r=pathlib.Path.home()/"l1sw-private-skills"/"issue-analyzer"
skip={"data","output","vendor",".git"}
want=dict(l.split("  ",1)[::-1] for l in (r/"PACKAGE_CONTENTS.sha256").read_text("utf8").splitlines())
want={k:v for k,v in want.items() if k.split("/")[0] not in skip}
have={}
for p in r.rglob("*"):
    n=p.relative_to(r).as_posix()
    if p.is_file() and n.split("/")[0] not in skip and "__pycache__" not in p.parts and n!="PACKAGE_CONTENTS.sha256":
        have[n]=hashlib.sha256(p.read_bytes()).hexdigest()
print("VERSION",(r/"VERSION").read_text().strip())
for n in sorted(set(want)|set(have)):
    if want.get(n)!=have.get(n):
        print("ADDED" if n not in want else "MISSING" if n not in have else "MODIFIED",n)
```

사내 기능이 코어 안에 추가된 경우에는 provider로 옮긴다. 코어 파일이 바뀌거나 빠진 경우에는 이 절차 대신 [기존 통합 인계 r0001](L1_ISSUE_ANALYZER_V01152_TO_V01158_CORE_DRIFT_INTEGRATION_HANDOFF_r0001_20261223_KST.md)을 따른다.

## 10. 아직 확인되지 않은 것

| ID | 항목 | 확인 전 처리 |
|---|---|---|
| U1 | QB의 정확한 의미와 형식, AXF 안에서 읽는 방법 | 빌드 식별자로 보고, 읽지 못하면 `UNKNOWN` |
| U2 | 현재 parser가 그룹 스킬인지, 모듈 안에 사본을 둘 수 있는지, 따로 설치해야 하는지 | 그룹 스킬 호출 없이 설계. 승인 전 복사하지 않음 |
| U3 | crash report 형식과 QB, CP Time, 실패 조건, cell 포함 여부 | 없는 값은 `null` |
| U4 | `convert.py`의 심볼 인자 이름, 심볼 없이 실행할 때의 동작, manifest 필요 여부. 인자 이름은 사내에만 기록 | 심볼 사용 여부 미확인 |
| U5 | split과 KFLT의 정확한 의미, 예상 조각 수를 아는 방법, 하나의 SDM으로 합칠 수 있는지 | coverage `UNKNOWN`, 이어 붙이지 않음 |
| U6 | CP Time의 단위, epoch, 되돌아가는 비트 수와 각각의 근거. 변환된 TXT의 표시 단위 | `UNKNOWN`, 결합하지 않음 |
| U7 | 유실과 로그 종류를 추출 도구가 알려 주는지 | coverage `UNKNOWN` |
| U8 | 도구의 부속 파일 범위와 결과에 영향을 주는 설정 목록 | digest `null`, 재사용 안 함 |
| U9 | 추출 시간과 파일 크기, Windows 또는 Linux | §7 실측 |
| U10 | 그룹 스킬 기능을 참고하거나 옮겨 쓸 수 있는 승인 범위 | 승인 확인 전 복사하지 않음 |
| U11 | 정상 절차 자료와 1분 이전 로그의 확보 가능 여부 | 없으면 원인 미확인 |

r0004 검토에서 이미 확인한 항목은 다시 조사하지 않고 결과만 적는다.

## 11. 업무 GPT 전달용 프롬프트

> 이 인계서 r0005에 따라 Issue Analyzer 전용 사내 독립 모듈 두 개의 설계를 검토해줘. 하나는 SDM 모듈이고 하나는 crash 모듈이며, 둘 다 업무 GPT가 관리해. r0004에서 이미 확인한 내용은 다시 조사하지 말고, 바뀐 §2 책임 구분, §4.2 digest, §4.6 SDM 모듈 계약, §5.2 CP Time 근거, §5.3 split/KFLT, §6.4 심볼 전달 결함, §9 설치 절차를 중심으로 봐줘. 두 모듈과 코어의 구현, 등록은 하지 마. SDM 모듈은 심볼 전달, parser 설정, split/KFLT 처리를 맡고, 공개 코어가 갱신돼도 파일과 설정이 충돌하지 않아야 해. 현재 코어에서 v1로 먼저 동작하고 이후 v2로 옮길 수 있는지도 판정해. 그룹 스킬에는 실행 의존성을 두지 않아. §10에서 아직 모르는 항목은 읽기 전용으로 조사하고, 확인하지 못하면 UNKNOWN으로 남겨. 특히 convert.py의 실제 심볼 인자와 심볼 없이 실행할 때의 동작, parser를 그룹 스킬 없이 쓸 수 있는 방법을 확인해줘. v0.11.61 설치는 §9 절차를 실행자에게 전달하고, 사내 설치 승인을 확인한 뒤 진행하게 해. 300초 초과와 재개 방식은 정하지 말고 §7의 실측 결과를 모아. 사내 코드, crash report 원문, 로그, 실제 QB, 내부 경로와 도구 이름은 외부로 보내지 마. 결과는 아래 양식으로 50줄 이내로 회신해.

- WORK/REV, 설치 버전, 문서 4개 이동 여부, `--check-only` 결과, v0.11.61 설치 결과
- U1~U11: 답 / UNKNOWN / 확인 방법
- `convert.py`: 심볼 지원 여부, 필수 여부, 심볼이 없을 때의 동작. 인자 이름은 적지 않음
- SDM 모듈: v1 선행 가능 여부, `ia-sdm/2` ACCEPT 또는 CHANGE와 이유, parser를 독립적으로 두는 방법
- 계약: digest, CP Time 근거, split/KFLT별 ACCEPT 또는 CHANGE와 이유
- I1~I5: 모듈별 충족 가능 여부와 실행 의존성이 남는 부분
- §7 실측: 사례 수, 단계별 최소·중앙·최대 시간과 크기. 없으면 NOT_RUN
- 코어 변경안 C0~C8에 대한 의견과 구현 순서
- BLOCKER 한 줄, NEXT_ACTION 한 가지와 담당

## 12. 확인 범위

공개 v0.11.60과 v0.11.61을 Linux에서 합성 입력으로 확인했다. 확인한 것은 §3.3의 갱신 시 provider 보존, §6.3 표의 동작, §4.6의 v1 동작과 한계, §6.4의 심볼 전달 결함, §9의 문서 4개 이동과 설치 절차다. CP Time 처리는 코드로 확인했다. 설계한 계약과 변경안은 구현하거나 시험하지 않았다. 사내 그룹 스킬과 `convert.py`, 실제 crash report, AXF, trace, Windows 동작, skill-updater를 통한 갱신, 독립 리뷰는 NOT_RUN이다. 이 문서의 게시는 구현 승인이나 사내 실행을 뜻하지 않는다.
