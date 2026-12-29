# Issue Analyzer 전용 crash provider 계약 및 코어 변경 설계

r0004 · 2026-12-29 KST · ISSUE-ANALYZER-20261114-001
업무 GPT, 공개 코어 개발 담당 공용 설계 · **설계 방향 동의, 구현 보류**

**r0004 개정:** 사용자 검토 의견을 반영했다. 이 문서만으로 진행하며 [r0003](L1_ISSUE_ANALYZER_CRASH_MODULE_DESIGN_HANDOFF_r0003_20261229_KST.md) 이하는 이력으로 둔다.

| 바뀐 점 | 내용 |
|---|---|
| 구현 주체 | 별도 그룹 스킬이 아니라 **Issue Analyzer 전용 사내 독립 provider**로 만든다. 기존 그룹 스킬은 필요한 기능을 참고만 하고 실행할 때 의존하지 않는다 |
| 충돌 방지 | 코어 새 버전을 설치해도 provider가 그대로 동작하도록 위치와 호환 규칙을 정했다(§3) |
| 추가한 계약 | AXF/QB 검증, CP Time 단위와 epoch, coverage, 확인할 수 없는 프레임(§5) |
| 확정을 미룬 것 | 300초 초과 처리와 재개 방식. 사내 실측 후 정한다(§7) |

## 1. 확정 사항과 현재 상태

- 콜스택, 유형, 실패 조건은 crash report에서 읽는다.
- last min trace는 SDM으로 추출하고, 이후는 기존 Issue Analyzer pipeline을 재사용한다.
- 두 입력은 서로 독립적으로 성공하거나 실패한다. 코어가 산출물을 직접 검증한다.
- 사용자 설명에 따르면 crash의 약 90%는 앞선 L1 시나리오 이슈의 결과다. crash 지점은 증상으로 보고 정상 절차의 첫 이탈부터 근거로 연결한다. 이 비율을 판정값으로 쓰지 않으며, 콜스택으로 담당을 판정하지 않는다.
- **사내 설치 상태:** v0.11.60이 설치되어 있고 v0.11.61은 core drift 보호로 설치되지 않았다. 설계 검토는 v0.11.60에서 진행할 수 있다. 달라진 파일 확인은 §9에서 한다.
- 코드, 등록, 설치, 배포는 사용자가 보류를 해제한 뒤 시작한다.

기준 원본: [issue-analyzer_v0_11_61_1229.zip](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-skill-updater-0548/issue-analyzer_v0_11_61_1229.zip), 488334 B, SHA-256 `a967f90fe740f756c442a11b57c056955b9b2329648ddcf13d01b5767142498b`. 이 설계에 걸리는 v0.11.60과의 차이는 인용 대조 `evidence_check.py`뿐이다. C5, V9, P15는 v0.11.61 이상이 필요하다.

## 2. 전체 구조와 책임

| 채널 | 입력 | provider 결과 | 코어가 이어서 하는 일 |
|---|---|---|---|
| `crash_report` | crash report, 필요하면 AXF | 유형, 실패 조건과 값, 시각, 대상, 콜스택, 원문 줄 번호 | 원문 대조, 역추적 시작점과 검색어로 사용 |
| `last_min_trace` | SDM을 꺼낼 원본 | 검증 정보가 붙은 SDM 파일 | 산출물 검증 후 기존 SDM 변환부터 실행 |

1. **S0_CRASH_INTAKE (신규):** 기존 `S1_LOG_PREP` 앞에서 입력을 고정하고 채널마다 provider를 따로 호출한다. 결과와 산출물을 검증한다.
2. **기존 단계:** 검증된 SDM을 로그 입력으로 넘겨 변환, 추출, 지식 조회, 코드 확인, 대조를 진행한다.
3. **결합:** 빌드, 시계, 대상이 맞을 때만 crash 시각을 trace 위에 놓고 앞선 시나리오를 확인한다.
4. **판정과 보고서:** 확보한 채널과 계약 검증 결과에 따라 판정 범위를 정한다.

| 책임 | 사내 전용 provider | 공개 코어 |
|---|---|---|
| crash report 해석, 심볼 해석, SDM 추출 | 담당 | 관여하지 않음 |
| 사내 형식과 도구 관련 정보 | provider 안에만 둠 | 포함하지 않음 |
| SDM 변환과 로그 분석 | 하지 않음 | 기존 pipeline |
| 산출물 해시, 경로, 시간 범위 검증 | 선언값 제공 | 직접 확인해 판정 |
| 원인, 등급, 담당, 보고서 | 하지 않음 | 담당 |

- trace 원본이 이미 `.sdm`이면 provider를 부르지 않고 기존 입력 경로로 넘긴다.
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

기존 코어의 SDM 변환기 설정은 provider와 별개이며 이번에 바꾸지 않는다. 다만 v0.11.61의 기본 외부 변환기는 `sdm2-parser` 스킬이다. 사내에서 이것이 그룹 스킬이라면 의존성 금지를 SDM 변환 단계까지 적용할지 확인해야 한다(§10 U2).

### 3.2 위치와 구성

- provider는 코어 밖의 `IA_PROVIDER_HOME`에 둔다. 기본 위치는 사용자 홈의 `.issue-analyzer/providers/`다. 코어의 `scripts/`나 다른 폴더에는 파일을 추가하지 않는다.
- 진입 파일은 하나이고 나머지 모듈은 전용 하위 폴더에 둔다. `python -I`로 실행되면 옆 파일을 자동으로 import할 수 없으므로 진입 파일이 자기 폴더를 명시해 불러온다.
- 코어는 진입 파일의 해시만 확인한다. provider는 전체 파일의 해시 목록을 갖고, 진입 파일에 그 목록의 해시를 넣는다. 실행할 때마다 목록을 확인하고 다르면 해석하지 않고 종료한다. 이렇게 하면 진입 파일 해시 하나로 전체를 고정할 수 있다.
- provider의 버전, 백업, 배포는 코어와 따로 관리한다.

### 3.3 버전 호환

| 상황 | 처리 |
|---|---|
| 코어만 새 버전으로 바뀜 | provider 파일과 `providers.json`을 건드리지 않는다. 설치 후 `describe`로 계약 버전을 확인한다 |
| 계약에 선택 필드 추가 | `ia-crash/1`을 유지한다. 모르는 필드는 무시하고 기록한다 |
| 필수 필드나 의미 변경 | `ia-crash/2`로 올린다. 코어는 직전 버전도 함께 지원한다 |
| 지원하는 공통 버전이 없음 | crash 채널만 `PROVIDER_INCOMPATIBLE`로 끄고 기존 로그 분석은 계속한다 |
| provider만 새 버전으로 바뀜 | 기존 어댑터 등록 절차로 시험한 뒤 바꾼다. 실패하면 이전 등록을 유지한다 |

격리 환경에서 v0.11.60을 v0.11.61로 갱신했을 때 기본 위치의 provider 파일은 바뀌지 않았다. 현재의 core drift는 provider 구조와 별개이며, 달라진 코어 파일을 먼저 정리해야 한다.

## 4. 호출 계약 `ia-crash/1` (r0004 초안)

### 4.1 호출 방식

- 봉투는 기존 `ia-provider/1`을 유지한다. `python -I <진입 파일> ia-provider/1 crash`로 실행하고 stdin과 stdout으로 JSON을 한 건씩 주고받는다. 응답의 `request_sha256`은 받은 원문 바이트의 해시다.
- 응답 JSON은 1 MiB까지다. SDM은 파일로 전달한다.
- 종료 코드 0은 응답을 정상적으로 만들었다는 뜻이다. 해석 실패는 종료 코드 0과 `FAILED`로 알린다.
- `op`는 두 가지다. `describe`는 업무 파일을 읽지 않고 provider 버전, 지원 계약, 채널, 입력 형식을 돌려준다. `run`은 **채널 하나**를 처리한다.
- 채널마다 따로 호출하므로 한쪽이 시간 초과되어도 다른 쪽 결과는 남는다. 호출 한 번의 상한은 기존과 같은 300초다. 넘는 경우의 처리는 §7에서 정한다.

### 4.2 요청

```json
{
  "schema": "ia-crash/1",
  "op": "run",
  "channel": "crash_report",
  "job_key": "<코어가 계산한 SHA-256>",
  "exchange_dir": "<이 작업 전용 폴더의 절대 경로>",
  "inputs": {
    "crash_report": {"path": "<절대 경로>", "size_bytes": 1000, "sha256": "<해시>"},
    "axf": {"path": "<절대 경로>", "size_bytes": 100000, "sha256": "<해시>"}
  },
  "expected": {"branch": "<branch>", "qb": "<아는 경우만, 없으면 null>"}
}
```

- `job_key`는 계약 버전, 채널, 입력의 크기와 해시, 기대 QB, provider 버전과 진입 파일 해시로 만든다. 하나라도 바뀌면 이전 결과를 쓰지 않는다.
- `last_min_trace` 요청은 `inputs`에 `trace_source`를 넣는다. AXF는 crash report만으로 충분하면 생략한다.
- provider는 입력을 바꾸지 않고 `exchange_dir` 안에만 쓴다.

### 4.3 응답: `crash_report`

아래 값은 모두 가상 예시다. **확인할 수 없는 값은 빈 문자열이나 0이 아니라 `null`로 쓴다.**

```json
{
  "schema": "ia-crash/1",
  "job_key": "<요청과 같은 값>",
  "channel": "crash_report",
  "producer": {"name": "example-provider", "version": "1.0"},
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
    "epoch": {"kind": "BOOT", "id": "BOOT-1", "source": "REPORT"},
    "wrap_bits": 32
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
    {"id": "E6", "source": "crash_report", "line": 22, "text": "#2 0x3000"}
  ],
  "artifacts": []
}
```

### 4.4 응답: `last_min_trace`

```json
{
  "schema": "ia-crash/1",
  "job_key": "<요청과 같은 값>",
  "channel": "last_min_trace",
  "producer": {"name": "example-provider", "version": "1.0"},
  "status": "COMPLETE",
  "missing": [],
  "error": null,
  "identity": {"qb": {"value": "QB-EXAMPLE", "source": "TRACE", "evidence": null}, "axf": null},
  "clock": {
    "domain": "CP",
    "unit": "ms",
    "ticks_per_second": 1000,
    "epoch": {"kind": "BOOT", "id": "BOOT-1", "source": "TRACE"},
    "wrap_bits": 32
  },
  "coverage": {
    "status": "PARTIAL",
    "requested": {"start": "30000", "end": "90000"},
    "actual": {"start": "30500", "end": "90000"},
    "ends_at_crash": true,
    "gaps": [{"start": "45000", "end": "45200", "reason": "DROPPED"}],
    "dropped_records": 12,
    "log_sources": {"included": ["EXAMPLE_L1"], "excluded": [], "status": "KNOWN"}
  },
  "evidence": [],
  "artifacts": [{
    "id": "A1",
    "kind": "LAST_MIN_TRACE",
    "format": "SDM",
    "path": "artifacts/last_min_trace.sdm",
    "size_bytes": 5000000,
    "sha256": "<파일 해시>",
    "source": {"input": "trace_source", "sha256": "<입력 해시>"}
  }]
}
```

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
- 기존 SDM 변환에 쓰는 심볼 파일도 같은 빌드여야 한다. v0.11.61은 이 파일이 있는지만 확인하므로 QB 대조를 코어 변경안에 넣었다.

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

- 단위 변환이 가능하고 `epoch.id`가 같을 때만 `ALIGNED`로 결합한다. 서로 다르면 `UNALIGNED`, 하나라도 모르면 `UNKNOWN`이다. `UNKNOWN`과 `UNALIGNED`에서는 전후 관계로 원인을 확정하지 않는다.
- 단위를 숫자의 크기나 자릿수로 추정하지 않는다. crash report, 형식 명세, 도구 출력 중 어디에서 확인했는지 남긴다.
- 시각이 줄었을 때는 `wrap_bits`를 알고 한 번 되돌아간 것으로 설명될 때만 보정한다. 그 밖에는 reset 또는 순서 불명으로 표시한다.
- crash 시각이 trace 범위를 벗어나면 가장 가까운 줄에 임의로 붙이지 않는다. 허용 오차는 실측 전까지 정하지 않는다.

### 5.3 Coverage

| 필드 | 의미 |
|---|---|
| `requested`, `actual` | 요청한 구간과 실제로 얻은 구간. 시계는 같은 응답의 `clock`을 따른다 |
| `gaps`, `dropped_records` | 중간에 빠진 구간과 유실된 기록 수. 모르면 `null` |
| `ends_at_crash` | trace가 crash 시점까지 이어지는지. `true`, `false`, `null` |
| `log_sources` | 추출에 포함하거나 제외한 로그 종류 |
| `status` | `FULL`은 전체 구간, 유실 없음, 포함된 로그 종류가 모두 확인된 경우다. 일부가 빠지면 `PARTIAL`, 확인할 수 없으면 `UNKNOWN` |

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
- SDM 변환만 실패하면 provider를 다시 부르지 않고 기존 `convert-log`로 변환만 다시 한다.
- 코어는 `crash_state.json`에 채널별 결과, 오류, 시도 횟수, 검증된 해시를 원자적으로 저장한다.
- 보고서 첫 부분에 사용한 채널, 빠진 항목, QB, 시계, coverage 상태를 표시한다.

### 6.2 산출물과 계약 검증

| ID | 검사 | 실패 시 |
|---|---|---|
| V1 | `job_key`와 입력 해시가 현재 작업과 같음 | 채널 거절 |
| V2 | 경로가 `exchange_dir` 안의 상대 경로이며 `..`, 심볼릭 링크, 정션이 아님 | 산출물 거절 |
| V3 | 임시 파일명이 아니고 `kind`와 `format`이 허용 목록에 있음 | 산출물 거절 |
| V4 | 비어 있지 않고 크기 상한 이내. 상한은 실측 후 정함 | 산출물 거절 |
| V5 | 코어가 계산한 크기와 SHA-256이 같고 계산 중 바뀌지 않음 | 산출물 거절 |
| V6 | QB와 AXF 판정이 §5.1을 따름 | 심볼 제외, 결합 또는 확정 금지 |
| V7 | SDM 변환이 기록한 입력 해시가 V5와 같음 | 변환 결과 사용 금지 |
| V8 | 변환된 TXT가 기존 인코딩, 크기, 완료 표식, 변경 검사를 통과 | 변환만 재시도 |
| V9 | crash report 인용이 원문이나 텍스트 사본의 해당 줄과 같음 | 그 근거와 값 제외 |
| V10 | 단위, epoch, 시각 범위가 §5.2를 따름 | 결합하지 않음 |
| V11 | coverage 선언이 필수 필드를 갖추고 변환된 TXT와 맞음 | `UNKNOWN`으로 낮춤 |
| V12 | 프레임의 `index`가 빠짐없고 `resolution`과 값이 서로 맞음 | 맞지 않는 프레임을 `UNKNOWN`으로 처리 |

산출물이 거절돼도 다른 채널은 계속 쓴다. 같은 파일로 자동 재시도하지 않는다. 해시는 파일이 바뀌지 않았음을 확인할 뿐 내용이 맞다는 증거가 아니다. `exchange_dir`에는 업무 자료가 들어가므로 기존 실행 폴더의 접근 권한과 보관 규칙을 따른다.

### 6.3 코어 변경안 (구현 보류)

| 작업 | 대상 (`scripts/`) | 변경 |
|---|---|---|
| C0 역추적 결함 | `ia_diff.py`, `ia_log_anchor.py`, `ia_pipeline.py` | 상관 키 절차의 `NameError` 수정, crash에 가까운 회차부터 확인, 시나리오 단위 문맥, 로그 끝부분 검사 |
| C1 provider 호출 | `site_providers.py`, `adapter_config.py`, `adapter_intent.py` | `crash` 종류, `describe` 버전 확인, 응답 형식 검사, 시간 초과 시 하위 프로세스까지 종료 |
| C2 채널 상태와 검증 | 신규 `ia_crash.py` | `job_key`, `crash_state.json`, 부분 성공, V1~V7, V9~V12 |
| C3 입력과 단계 | `ia_pipeline.py`, `skillsilent/policy.json`, `skillsilent/contract.json` | `--crash-report`, `--crash-axf`, `--crash-source`, `S0_CRASH_INTAKE`, `--crash-retry <채널>`, `--crash-unavailable` |
| C4 SDM 연결 | `ia_pipeline.py`, `ia_conversion.py` | 검증된 SDM을 로그 입력으로 지정, 변환용 심볼의 QB 기록, 변환 실패 시 crash report만으로 진행 |
| C5 근거와 판정 | `evidence_check.py`, `ia_diff.py`, `ia_pipeline.py`, `ia_render.py` | crash report 인용 대조, 시계와 coverage에 따른 판정 제한, 첫 이탈 기준 담당 판정, 보고서 표시 |
| C6 시험과 문서 | `tests/`, `examples/`, `PROVIDERS.md` | 모의 provider, §8 시험, 연결 안내 |

기존 `ia_conversion.py`의 파일 지문, 원자적 저장, 하위 프로세스 종료, 결과 재사용을 재사용한다. 기존 `sdm`, `knowledge`, `trace` 계약과 SDM 변환기 선택, 등급 체계, 과거 보고서 읽기는 바꾸지 않는다.

| v0.11.61에서 확인한 동작 | 반영 |
|---|---|
| JSON 어댑터가 시간 초과되면 진입 프로그램만 종료되고 하위 프로그램은 계속 실행됨 | C1 |
| 진입 파일이 아닌 provider 파일이 바뀌어도 코어가 감지하지 못함 | §3.2의 해시 목록 |
| SDM 변환용 심볼은 파일이 있는지만 확인함 | C4 |
| 로그의 CP Time은 단위와 epoch 정보 없이 문자열로 읽힘 | C5 |
| 로그 앞 120,000줄만 검사하고 실패 줄은 앞에서 30개만 보관함 | C0 |
| 상관 키가 있는 절차 대조가 `NameError`로 종료되고 첫 회차만 확인함. v0.11.60도 같음 | C0 |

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
| P09 | SDM 변환 실패 후 재시도 → provider 추가 호출 0회 |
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

## 9. 진행 순서

| 단계 | 담당 | 완료 조건 | 상태 |
|---|---|---|---|
| D1 계약 검토 | 업무 GPT | §3~§5 항목별 ACCEPT 또는 CHANGE, 그룹 스킬에서 참고할 기능 목록 | 다음 단계 |
| D2 drift 확인 | 사내 실행자 | 아래 스크립트로 달라진 파일 목록 분류 | 다음 단계 |
| D3 실측 | 사내 실행자 | §7 측정값 | 미착수 |
| D4 계약 확정 | 설계 담당, 사용자 | D1과 D3 반영, R1~R3 중 하나 선택 | 대기 |
| 구현 1 | 공개 코어 담당 | C0와 관련 시험. crash 계약과 별개로 진행 가능 | **보류** |
| 구현 2 | 공개 코어 담당 | C1~C6과 §8 시험 | **보류** |
| 구현 3 | 사내 provider 담당 | I1~I5, 계약 시험, 단독 실행 시험 | **보류** |
| 통합 | 업무 GPT | 원인이 확인된 과거 crash로 비교. 시나리오 원인 3건 이상, 그 외 1건 이상 | **보류** |

되돌릴 때는 `crash` 등록만 해제한다. 기존 로그 분석은 그대로 동작해야 한다.

**D2 drift 확인 스크립트 (읽기 전용).** 설치본을 자신의 배포 목록과 비교해 달라진 파일명만 출력한다. 설치 경로가 다르면 `r`만 바꾼다.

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

자동 생성된 로그 파일 하나나 줄바꿈 변경만으로도 drift가 될 수 있다. 목록을 분류하기 전에 파일 삭제, 덮어쓰기, `PACKAGE_CONTENTS.sha256` 재생성, 강제 설치를 하지 않는다. 아무것도 나오지 않으면 내려받은 v0.11.61 폴더가 바뀌었는지 확인한다. 사내 기능이 코어 안에 있으면 provider로 옮길 후보로 표시한다. 전체 통합 절차는 [기존 통합 인계 r0001](L1_ISSUE_ANALYZER_V01152_TO_V01158_CORE_DRIFT_INTEGRATION_HANDOFF_r0001_20261223_KST.md)을 참고한다.

## 10. 아직 확인되지 않은 것

| ID | 항목 | 확인 전 처리 |
|---|---|---|
| U1 | QB의 정확한 의미와 형식, AXF 안에서 읽는 방법 | 빌드 식별자로 보고, 읽지 못하면 `UNKNOWN` |
| U2 | 기존 SDM 변환기가 그룹 스킬인지, 의존성 금지를 여기까지 적용할지 | 기존 변환기 설정 유지 |
| U3 | crash report 형식과 QB, CP Time, 실패 조건, cell 포함 여부 | 없는 값은 `null` |
| U4 | last min trace의 원본. 덤프에서 SDM을 꺼내는지, 이미 SDM인지 | 둘 다 지원 |
| U5 | CP Time의 단위, epoch, 되돌아가는 비트 수 | `UNKNOWN`, 결합하지 않음 |
| U6 | 유실과 로그 종류를 추출 도구가 알려 주는지 | coverage `UNKNOWN` |
| U7 | 추출 시간과 파일 크기, Windows 또는 Linux | §7 실측 |
| U8 | 그룹 스킬 기능을 참고하거나 옮겨 쓸 수 있는 승인 범위 | 승인 확인 전 복사하지 않음 |
| U9 | 정상 절차 자료와 1분 이전 로그의 확보 가능 여부 | 없으면 원인 미확인 |

## 11. 업무 GPT 전달용 프롬프트

> 이 인계서 r0004에 따라 Issue Analyzer 전용 사내 독립 crash provider의 설계를 검토해줘. 구현, 등록, 설치는 하지 마. 이 provider는 별도 그룹 스킬이 아니며, 기존 그룹 스킬에서는 필요한 기능만 참고하고 실행할 때 의존하지 않아야 해. 현재 설치본은 v0.11.60이고 v0.11.61은 core drift 보호로 설치되지 않았어. 먼저 §9의 스크립트로 달라진 파일을 확인하고 §10의 U1~U9를 읽기 전용으로 조사해. 확인하지 못한 항목은 UNKNOWN으로 남겨. 다음으로 그룹 스킬에서 참고할 기능과 전용으로 새로 만들 기능을 나누고, §3~§5 계약으로 실제 crash report와 last min trace를 표현할 수 있는지 판정해. 300초 초과와 재개 방식은 정하지 말고 §7의 실측 결과를 먼저 모아. 사내 코드, crash report 원문, 로그, 실제 QB, 내부 경로와 도구 이름은 외부로 보내지 마. 결과는 아래 양식으로 50줄 이내로 회신해.

- WORK/REV, 설치 버전, drift의 MODIFIED / ADDED / MISSING 건수
- MODIFIED와 MISSING의 파일명, ADDED는 자동 생성인지 사내 제작인지와 건수, 의도한 수정 여부
- U1~U9: 답 / UNKNOWN / 확인 방법
- 참고할 그룹 스킬 기능의 일반 명칭과 전용 구현 방안. 실행 의존성이 남는 부분
- I1~I5: 충족 가능 여부
- 계약: 호출, AXF/QB, CP Time, coverage, 프레임별 ACCEPT 또는 CHANGE와 이유
- §7 실측: 사례 수, 단계별 최소·중앙·최대 시간과 크기. 없으면 NOT_RUN
- 코어 변경안 C0~C6에 대한 의견
- BLOCKER 한 줄, NEXT_ACTION 한 가지와 담당

## 12. 확인 범위

공개 v0.11.61 코드를 읽고 Linux에서 합성 입력으로 확인했다. 확인한 것은 §3.3의 갱신 시 provider 보존, §6.3 표의 동작, drift 스크립트와 설치기 판정의 일치다. 그중 심볼 파일 확인과 CP Time 처리는 코드로 확인했다. 설계한 계약과 변경안은 구현하거나 시험하지 않았다. 사내 그룹 스킬, 실제 crash report, AXF, trace, Windows 동작, skill-updater를 통한 갱신, 독립 리뷰는 NOT_RUN이다. 이 문서의 게시는 구현 승인이나 사내 실행을 뜻하지 않는다.
