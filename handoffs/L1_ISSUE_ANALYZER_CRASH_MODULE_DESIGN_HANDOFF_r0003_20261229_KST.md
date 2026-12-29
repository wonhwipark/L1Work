# Issue Analyzer crash provider 계약 및 코어 변경 설계

r0003 · 2026-12-29 KST · ISSUE-ANALYZER-20261114-001
업무 GPT, 공개 코어 개발 담당 공용 설계 · **구현 보류**

**r0003 개정:** 사용자가 전달한 G0 결과에 맞춰 provider 계약과 코어 변경안을 다시 설계했다. 부분 성공, 시간 초과와 재개, 산출물 검증을 계약에 넣었다. [r0002](L1_ISSUE_ANALYZER_CRASH_MODULE_DESIGN_HANDOFF_r0002_20261229_KST.md)의 분석 원칙은 유지하며, 계약(§5), 코어 변경(§6), 진행 순서(§7)는 이 문서가 대체한다.

## 1. 확정 사항과 상태

| G0 결과 | 설계 반영 |
|---|---|
| 그룹 스킬 독립 구현 | crash 해석은 Issue Analyzer와 분리된 그룹 스킬이 맡는다. 코어는 얇은 연결 파일을 거쳐 호출하고 스킬 내부에 의존하지 않는다 |
| 콜스택은 crash report 참조 | 콜스택, 유형, 실패 조건은 crash report에서 읽는다. 코어가 원문의 줄까지 대조한다 |
| last min trace는 SDM 추출 후 기존 pipeline 재사용 | 그룹 스킬은 SDM 파일까지만 제공한다. 변환, 추출, 대조, 보고서는 기존 코어 단계를 쓴다 |
| 구현 보류 | 설계와 시험 기준만 확정한다. 코드, 등록, 설치, 배포는 하지 않는다 |

**해석한 부분:** "그룹 스킬 독립 구현"은 crash 해석을 별도 그룹 스킬로 새로 구현한다는 뜻으로 읽었다. 기존 그룹 스킬을 쓰거나 다른 주체가 구현해도 §3 계약은 같고 연결 파일과 담당만 달라진다.

**유지하는 원칙:** 사용자 설명에 따르면 crash의 약 90%는 앞선 L1 시나리오 이슈의 결과다. crash 지점은 증상으로 보고, 정상 절차의 첫 이탈부터 crash까지 근거로 연결한다. 콜스택으로 담당을 판정하지 않으며, 근거가 없으면 미확인으로 남긴다. 이 비율을 판정 점수나 기본값으로 쓰지 않는다.

기준 원본: [issue-analyzer_v0_11_61_1229.zip](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-skill-updater-0548/issue-analyzer_v0_11_61_1229.zip), 488334 B, SHA-256 `a967f90fe740f756c442a11b57c056955b9b2329648ddcf13d01b5767142498b`.

## 2. 전체 구조

입력은 두 갈래이며 서로 독립적으로 성공하거나 실패한다.

| 채널 | 입력 | 그룹 스킬 결과 | 코어가 이어서 하는 일 |
|---|---|---|---|
| `crash_report` | crash report | 유형, 실패 조건과 값, 시각, 대상, 콜스택, 원문 줄 번호 | 원문 대조, 역추적 시작점과 검색어로 사용 |
| `last_min_trace` | SDM을 꺼낼 원본 | 검증 정보가 붙은 SDM 파일 | 산출물 검증 후 기존 SDM 변환부터 그대로 실행 |

1. **S0_CRASH_INTAKE (신규):** 입력을 고정하고 provider를 호출해 채널별 결과와 산출물을 검증한다. 기존 `S1_LOG_PREP`보다 앞에 둔다. SDM이 기존 로그 입력이 되기 때문이다. r0002의 "`S1_LOG_ANCHOR` 뒤" 위치를 바꾼 것이다.
2. **기존 단계:** 검증된 SDM을 로그 입력으로 넘겨 변환, 추출, anchor, 지식 조회, 코드 확인, 대조를 진행한다.
3. **결합:** crash 시각과 대상으로 trace 안의 위치를 맞추고, 그 앞의 시나리오를 거꾸로 확인한다.
4. **판정과 보고서:** 확보한 채널에 따라 할 수 있는 판정의 범위를 정한다(§4.1).

| 책임 | 그룹 스킬 | 연결 파일 (`IA_PROVIDER_HOME`) | 공개 코어 |
|---|---|---|---|
| crash report 해석, SDM 추출 | 담당 | 전달 | 관여하지 않음 |
| 그룹 스킬 고유 형식과 계약 간 변환 | 자체 형식 유지 | 담당 | 관여하지 않음 |
| 자체 작업의 이어 하기 | 담당 | 상태 전달 | 다시 호출할지 결정 |
| SDM 변환과 로그 분석 | 하지 않음 | 하지 않음 | 기존 pipeline |
| 산출물 해시와 경로 검증 | 목록 제공 | 목록 전달 | 직접 다시 계산해 판정 |
| 원인, 등급, 담당, 보고서 | 하지 않음 | 하지 않음 | 담당 |

- 코어 배포본에 그룹 스킬의 이름, 경로, 명령을 넣지 않는다. 그 정보는 연결 파일과 사내 설정에만 둔다.
- 그룹 스킬은 Issue Analyzer 없이도 단독으로 실행하고 시험할 수 있어야 한다.
- 사용자가 준 trace 원본이 이미 `.sdm`이면 provider를 부르지 않고 기존 입력 경로로 바로 넘긴다.
- `--log-input`을 함께 주면 그 로그를 분석에 쓴다. 추출된 trace는 검증해 보관하고, 두 로그를 합치지 않는다.

## 3. Provider 계약 `ia-crash/1` (r0003 초안)

r0001과 r0002의 같은 이름 초안을 대체한다. 앞선 초안은 구현된 적이 없어 버전 번호를 유지한다.

### 3.1 호출 방식

- 봉투는 기존 `ia-provider/1`을 유지한다. `python -I <진입 파일> ia-provider/1 crash`로 실행하고, stdin과 stdout으로 JSON을 한 건씩 주고받는다. 응답의 `request_sha256`은 받은 원문 바이트의 해시다.
- 응답 JSON은 1 MiB까지, 호출 한 번은 최대 300초다. SDM은 JSON에 넣지 않고 파일로 전달한다.
- 종료 코드 0은 응답을 정상적으로 만들었다는 뜻이다. 해석 실패는 종료 코드 0과 채널별 `FAILED`로 알린다. 0이 아닌 코드와 형식 오류는 호출 자체의 실패다.

| `op` | 동작 |
|---|---|
| `describe` | 버전, 지원 채널과 입력 형식을 돌려준다. 업무 파일을 읽지 않으며 등록 시험에 쓴다 |
| `run` | 작업을 시작하거나 이어서 한다. 같은 `job_key`로 여러 번 불러도 결과가 같아야 한다 |
| `cancel` | 진행 중인 작업을 멈추고 임시 파일을 정리한다. 완료된 산출물은 지우지 않는다 |

### 3.2 `run` 요청

```json
{
  "schema": "ia-crash/1",
  "op": "run",
  "job_key": "<코어가 계산한 SHA-256>",
  "attempt": 1,
  "budget_seconds": 240,
  "exchange_dir": "<이 작업 전용 폴더의 절대 경로>",
  "channels": ["crash_report", "last_min_trace"],
  "inputs": {
    "crash_report": {"path": "<절대 경로>", "size_bytes": 1000, "sha256": "<해시>"},
    "trace_source": {"path": "<절대 경로>", "size_bytes": 100000, "sha256": "<해시>"}
  },
  "context": {"branch": "<branch>", "build": "<아는 경우만>"}
}
```

- `job_key`는 계약 버전, 입력의 크기와 해시, 요청 채널, provider 버전과 진입 파일 해시로 만든다. 하나라도 바뀌면 새 작업이며 이전 결과를 섞지 않는다.
- `budget_seconds`는 호출 제한 시간보다 짧게 준다. provider는 이 시간 안에 결과나 `RUNNING`을 돌려준다.
- `channels`에는 아직 끝나지 않은 채널만 넣는다. 이미 검증된 채널은 다시 요청하지 않는다. 이때 `job_key`는 최초 요청 채널로 계산한 값을 유지한다.
- provider는 입력을 바꾸지 않고 `exchange_dir` 안에만 쓴다.

### 3.3 `run` 응답

아래 값은 모두 가상 예시다. crash report는 끝났고 SDM 추출은 진행 중인 경우다.

```json
{
  "schema": "ia-crash/1",
  "job_key": "<요청과 같은 값>",
  "producer": {"name": "example-provider", "version": "1.0"},
  "channels": {
    "crash_report": {
      "status": "COMPLETE",
      "data": {
        "build": "BUILD-EXAMPLE",
        "type": "ASSERT",
        "reason": "assert failed: example_state == READY",
        "time": {"wall": "", "cp_time": "90000"},
        "context": {"core": "", "task": "ExampleTask"},
        "scope": {"cell": "0", "stack": "0"},
        "trigger": {
          "condition": "example_state == READY",
          "values": [{"name": "example_state", "value": "IDLE", "evidence": "E1"}]
        },
        "frames": [
          {"index": 0, "role": "HANDLER", "symbol": "ExampleAssertHandler", "file": "", "line": 0, "evidence": "E2"},
          {"index": 1, "role": "SITE", "symbol": "ExampleFunction", "file": "example/path.c", "line": 100, "evidence": "E3"}
        ]
      },
      "evidence": [
        {"id": "E1", "source": "crash_report", "line": 12, "text": "example_state=IDLE"},
        {"id": "E2", "source": "crash_report", "line": 20, "text": "#0 ExampleAssertHandler"},
        {"id": "E3", "source": "crash_report", "line": 21, "text": "#1 ExampleFunction example/path.c:100"}
      ],
      "artifacts": [],
      "missing": [],
      "error": null
    },
    "last_min_trace": {
      "status": "RUNNING",
      "progress": {"step": "EXTRACT_SDM", "sequence": 3},
      "retry_after_seconds": 30,
      "artifacts": [],
      "missing": [],
      "error": null
    }
  }
}
```

SDM 추출이 끝나면 `last_min_trace`는 다음과 같다.

```json
{
  "status": "COMPLETE",
  "artifacts": [{
    "id": "A1",
    "kind": "LAST_MIN_TRACE",
    "format": "SDM",
    "path": "artifacts/last_min_trace.sdm",
    "size_bytes": 5000000,
    "sha256": "<파일 해시>",
    "source": {"input": "trace_source", "sha256": "<입력 해시>"},
    "build": "BUILD-EXAMPLE",
    "time_range": {"clock": "CP", "start": "30000", "end": "90000"},
    "truncated": false
  }],
  "missing": [],
  "error": null
}
```

### 3.4 채널 상태

| 상태 | 의미 | 결과 사용 |
|---|---|---|
| `COMPLETE` | 요청한 내용을 모두 얻음 | 검증 후 사용 |
| `PARTIAL` | 일부만 얻고 끝남. 빠진 항목을 `missing`에 적음 | 검증된 부분만 사용 |
| `RUNNING` | 진행 중. `progress.sequence`는 실제로 진행됐을 때만 증가 | 사용하지 않고 재개를 기다림 |
| `FAILED` | 얻지 못함. `error.code`와 `error.retryable` 필수 | 사용하지 않음 |
| `NOT_AVAILABLE` | 입력이 없거나 해당 자료가 원래 없음 | 사용하지 않음. 재시도 안 함 |

- 오류 코드는 `INPUT_UNSUPPORTED`, `INPUT_CORRUPT`, `BUILD_MISMATCH`, `ACCESS_DENIED`, `TOOL_FAILED`, `TOOL_TIMEOUT`, `INTERNAL`이다. 재시도할 수 있는 것은 뒤의 셋뿐이다.
- 전체 상태는 provider가 보고하지 않는다. 채널 상태를 보고 코어가 정한다.
- 실패 조건을 읽지 못하고 콜스택만 얻었으면 `PARTIAL`과 `missing: ["trigger"]`다. 추정한 값으로 채우지 않는다.
- crash report가 텍스트가 아니면 읽을 수 있는 사본을 `CRASH_REPORT_TEXT` 산출물로 함께 준다. 이때 `evidence.source`는 그 산출물의 `id`다.
- `type`은 `WDT`, `ASSERT`, `DATA_ABORT`, `NULL_POINTER`, `OOB`, `PANIC`, `HANG`, `UNKNOWN`으로 시작한다. `role`은 `HANDLER`, `SITE`, `CALLER`다.

## 4. 코어의 처리 규칙

### 4.1 부분 성공

| crash report | trace | 진행 | 판정 범위 |
|---|---|---|---|
| 사용 가능 | 사용 가능 | 시나리오 역추적 전체 | 기존 근거 규칙에 따라 원인 확정 가능 |
| 사용 가능 | 없음 | crash 요약과 관련 코드 확인 | 시나리오 원인은 미확인. 필요한 로그를 요청 |
| 없음 | 사용 가능 | 기존 로그 분석. 로그의 crash 줄을 시작점으로 사용 | 실패 조건을 확인할 수 없으면 후보까지 |
| 없음 | 없음 | 사용자 로그가 있으면 기존 분석, 없으면 입력 요청 | 기존과 동일 |

- `PARTIAL`인 채널은 `missing`에 따라 판단한다. 시각이나 대상이 없으면 trace와 자동으로 연결하지 않는다.
- 한 채널의 실패로 다른 채널의 검증된 결과를 버리지 않는다. 다시 할 때는 실패한 채널만 요청한다.
- 두 채널의 빌드가 다르면 결합하지 않는다. 한쪽이라도 빌드를 모르면 결합하되 원인을 확정하지 않는다.
- **1분의 한계:** 첫 이탈이 trace 시작 전에 있었을 수 있다. 진행 중이던 시나리오의 시작이 trace 안에 없으면 `TRACE_WINDOW_INSUFFICIENT`를 남기고 더 긴 로그를 요청한다. trace의 첫 이상을 최초 원인으로 단정하지 않는다.
- 보고서 첫 부분에 어떤 채널을 썼고 무엇이 빠졌는지 표시한다.

### 4.2 시간 초과와 재개

코어는 실행 폴더에 `crash_state.json`을 두고 기존 변환 상태와 같은 방식으로 원자적으로 저장한다. 채널별 상태, 시도 횟수, 누적 시간, 마지막 `progress.sequence`, 검증된 산출물 해시를 기록한다.

| 상황 | 처리 |
|---|---|
| `RUNNING` | 끝난 채널을 저장하고 `WAITING_CRASH_PROVIDER`로 종료한다. 다음 행동으로 기존 `resume --state` 명령을 보여 준다 |
| 호출 제한 시간 초과 | 하위 프로세스까지 종료한다. 저장된 채널은 유지하고 재시도 가능으로 기록한다 |
| `resume` 실행 | 입력과 provider 지문을 다시 확인한 뒤 끝나지 않은 채널만 같은 `job_key`로 요청한다 |
| 코어가 도중에 종료됨 | 응답을 받지 못한 호출은 결과를 모르는 상태로 둔다. 같은 `job_key`로 다시 불러 확인한다 |
| 진행 없음 | 같은 `sequence`가 연속 3회면 `STALLED`로 멈춘다 |
| 한도 도달 | 호출 12회 또는 누적 30분이면 멈춘다. 두 값은 제안이며 사내 실측 후 정한다 |
| 입력 또는 provider 변경 | 새 `job_key`로 처음부터 한다. 이전 산출물은 쓰지 않는다 |
| SDM 변환만 실패 | provider를 다시 부르지 않고 기존 `convert-log`로 변환만 다시 한다 |

- 한 번의 `analyze`나 `resume`에서는 provider를 한 번만 부른다. 코어 안에서 기다리며 반복 호출하지 않고, 예약 작업도 만들지 않는다.
- 300초 안에 끝나지 않는 추출은 그룹 스킬이 자체 작업으로 이어 가고 `RUNNING`을 돌려준다. 작업을 나누거나 분리해 실행할 수 없으면 시간 초과가 반복되므로 이 방식이 가능한지 먼저 확인한다(§8 U4).
- 사용자는 끝난 채널만으로 진행하도록 선택할 수 있다. 이 선택과 빠진 채널을 보고서에 남긴다.
- 동시에 두 번 재개하면 하나만 진행하고 다른 쪽은 `BUSY`로 끝낸다.

### 4.3 산출물 검증

아래를 모두 통과한 산출물만 다음 단계로 넘긴다. provider가 적은 해시는 비교용이며 코어가 직접 계산한다.

| ID | 검사 |
|---|---|
| V1 | 응답의 `job_key`가 현재 작업과 같고, 목록의 `source.sha256`이 고정한 입력과 같다 |
| V2 | `path`는 `exchange_dir` 안의 상대 경로다. 절대 경로, `..`, 심볼릭 링크, 정션, 일반 파일이 아닌 대상은 거절한다 |
| V3 | 이름이 임시 파일(`.tmp`, `.part`, `.partial`)이 아니고 `kind`와 `format`이 허용 목록에 있다 |
| V4 | 파일이 비어 있지 않고 크기 상한 이내다. 상한은 사내 실측 후 정한다 |
| V5 | 코어가 계산한 크기와 SHA-256이 목록과 같고, 계산하는 동안 파일이 바뀌지 않았다 |
| V6 | 알려진 빌드와 crash 시각이 두 채널에서 서로 맞는다. 시계 종류가 다르면 비교하지 않고 미확인으로 둔다 |
| V7 | SDM 변환이 기록한 입력 해시가 V5의 해시와 같다. 검증 후 바뀐 파일의 사용을 막는다 |
| V8 | 변환된 TXT가 기존 인코딩, 크기, 완료 표식, 변경 검사를 통과한다 |
| V9 | crash report 인용은 원문이나 텍스트 사본의 해당 줄과 같다. 다르면 그 근거와 이를 쓰는 값을 제외한다 |

- V1~V5 실패는 `ARTIFACT_REJECTED`다. 같은 파일로 자동 재시도하지 않는다. 다른 채널은 계속 쓴다.
- V6 불일치는 채널을 버리지 않고 결합만 막는다. V7과 V8 실패는 변환 단계만 다시 한다.
- 목록에 없는 파일은 쓰지 않는다. `truncated: true`인 trace는 쓸 수 있지만 "없음"을 근거로 한 판정에는 쓰지 않는다.
- 해시는 파일이 바뀌지 않았음을 확인할 뿐, 내용이 맞거나 승인됐다는 증거가 아니다.
- `exchange_dir`에는 업무 자료가 들어간다. 기존 실행 폴더의 접근 권한과 보관 규칙을 따르고 외부로 보내지 않는다.

## 5. 코어 변경안 (구현 보류)

기존 기능을 먼저 재사용하고 새 코드는 채널 상태와 산출물 검증에 한정한다.

| 작업 | 대상 (`scripts/`) | 변경 | 재사용 |
|---|---|---|---|
| C0 역추적 결함 | `ia_diff.py`, `ia_log_anchor.py`, `ia_pipeline.py` | 상관 키 절차의 `NameError` 수정, crash에 가까운 회차부터 확인, 시나리오 단위 문맥, 로그 끝부분 검사 | 기존 절차·값 대조 |
| C1 provider 호출 | `site_providers.py`, `adapter_config.py`, `adapter_intent.py` | `crash` 종류, 응답 형식 검사, 시간 초과 시 하위 프로세스 종료, `describe` 등록 시험 | 봉투, 해시 고정, 등록과 복원 |
| C2 채널 상태와 검증 | 신규 `ia_crash.py` | `job_key`, `crash_state.json`, 부분 성공, 재개, V1~V7, V9 | `ia_conversion.py`의 지문, 원자적 저장, 프로세스 종료 |
| C3 입력과 단계 | `ia_pipeline.py`, `skillsilent/policy.json`, `skillsilent/contract.json` | `--crash-report`, `--crash-source`, `S0_CRASH_INTAKE`, 재개 옵션 | `analyze`, `resume`, `next_action` |
| C4 SDM 연결 | `ia_pipeline.py` | 검증된 SDM을 선택된 로그 입력으로 지정. 변환 실패 시 crash report만으로 진행하는 분기 | `_run_conversion_for_state`, `convert-log`, V8 |
| C5 근거와 판정 | `evidence_check.py`, `ia_pipeline.py`, `ia_render.py` | crash report를 인용 원본에 추가, 첫 이탈 기준 담당 판정, 채널별 등급 상한, 보고서 표시 | 기존 등급과 담당 규칙 |
| C6 시험과 문서 | `tests/`, `examples/`, `PROVIDERS.md` | 모의 crash provider, §6 시험, 사내 연결 안내 | 기존 시험 실행기 |

재개 옵션은 세 가지다.

- `--crash-retry <채널>`: 실패한 채널만 다시 요청한다. 한도는 초기화하지 않는다.
- `--crash-accept-partial`: 끝난 채널만으로 진행한다.
- `--crash-unavailable`: provider 없이 기존 로그 분석으로 진행한다.

**v0.11.61에서 확인한 근거**

| 확인한 동작 | 설계 반영 |
|---|---|
| JSON 어댑터 호출은 시간 초과 시 진입 프로그램만 종료하고, 그것이 실행한 하위 프로그램은 계속 실행됨 (`site_providers.py`의 `query`) | C1. 연결 파일이 그룹 스킬을 실행하는 구조라 반드시 필요 |
| SDM 변환은 하위 프로세스까지 종료하고, 재시도, 결과 재사용, 변환본이나 입력의 변경 감지를 지원함 | C2와 C4에서 재사용 |
| SDM 변환이 실패하면 `analyze`가 그 자리에서 종료됨 | C4. crash report만 성공한 경우를 살림 |
| 로그 앞 120,000줄만 검사하고 실패 줄은 앞에서 30개만 보관함 | C0. crash 직전 trace는 끝부분이 중요 |
| 상관 키가 있는 절차 대조가 `NameError`로 종료되고 첫 회차만 확인함 | C0 |

**바꾸지 않는 것:** 기존 `sdm`, `knowledge`, `trace` 어댑터 계약, SDM 변환기 선택 규칙, 기존 등급 체계, 과거 보고서 읽기. crash 입력이 없으면 기존과 같은 결과가 나와야 한다.

## 6. 시험 기준

모의 자료로 시험한다. 현재는 모두 NOT_RUN이다.

| ID | 입력 → 기대 결과 |
|---|---|
| P01 | crash 입력 없음 → 기존 회귀와 출력 동일 |
| P02 | 두 채널 성공 → 기존 pipeline 완주, 최초 이탈과 crash 지점을 구분해 표시 |
| P03 | crash report만 성공 → 분석은 완료, 시나리오 원인은 미확인 |
| P04 | trace만 성공 → 기존 로그 분석 완주, 빠진 채널 표시 |
| P05 | 두 채널 실패 → 사용자 로그가 있으면 기존 분석, 없으면 입력 요청 |
| P06 | crash report 완료, trace `RUNNING` → 저장 후 종료, 재개 때 trace만 요청 |
| P07 | 호출 시간 초과 → 하위 프로세스 0개, 끝난 채널 보존, 재개 성공 |
| P08 | 진행 없음, 호출 한도, 누적 시간 한도 → 각각 멈추고 이유 표시 |
| P09 | 호출 도중 코어 종료 → 같은 `job_key`로 복구, 중복 산출물 없음 |
| P10 | 재개 전에 입력 또는 provider 변경 → 이전 결과 사용 0건 |
| P11 | 해시·크기 불일치, `..`, 절대 경로, 심볼릭 링크, 임시 이름, 빈 파일, 다른 작업의 산출물 → 모두 거절, 다른 채널 유지 |
| P12 | 검증 후 SDM 변경 → V7에서 차단 |
| P13 | SDM 변환 실패 후 재시도 → provider 추가 호출 0회 |
| P14 | 빌드 불일치, 시계 종류 불일치 → 결합과 원인 확정 0건 |
| P15 | crash report에 없는 인용 → 해당 근거와 값 제외 |
| P16 | 시나리오 시작이 trace보다 앞 → `TRACE_WINDOW_INSUFFICIENT`, 원인 확정 0건 |
| P17 | 같은 절차가 정상 후 crash 직전에 누락, 상관 키 포함 → 마지막 회차의 이탈 검출 |
| P18 | crash 줄이 120,000줄 뒤에 있음 → 검출 |
| P19 | 다른 모듈에서 ASSERT, 첫 이탈은 L1 → L1 분석 계속 |
| P20 | 동시에 두 번 재개 → 하나만 진행 |

Windows와 Linux에서 P07, P11, P20을 각각 확인한다.

## 7. 진행 순서와 보류 해제 조건

| 단계 | 담당 | 완료 조건 | 상태 |
|---|---|---|---|
| D1 계약 검토 | 업무 GPT | §3을 ACCEPT하거나 변경안 제출. 정상, 부분 성공, 진행 중, 실패 예시 JSON 확인 | 다음 단계 |
| D2 미확인 해소 | 업무 GPT, 사용자 | §8의 U1~U5 답 | 미확인 |
| D3 설계 확정 | 설계 담당 | D1과 D2를 반영하고 계약 고정 | 대기 |
| 구현 1 | 공개 코어 담당 | C0와 해당 시험 | **보류** |
| 구현 2 | 공개 코어 담당 | C1~C6과 P01~P20 | **보류** |
| 구현 3 | 그룹 스킬 담당 | 단독 시험과 §3 계약 시험 | **보류** |
| 통합 | 업무 GPT | 원인이 확인된 과거 crash로 비교. 시나리오 원인 3건 이상, 그 외 1건 이상 | **보류** |

- 구현 1은 crash 계약과 관계없이 따로 진행할 수 있다. 구현 2와 3은 계약을 고정한 뒤 동시에 진행할 수 있다.
- 구현은 사용자가 보류를 해제해야 시작한다. 사내 적용은 [기존 수정분 통합](L1_ISSUE_ANALYZER_V01152_TO_V01158_CORE_DRIFT_INTEGRATION_HANDOFF_r0001_20261223_KST.md) 이후다.
- 되돌릴 때는 provider 등록을 해제하면 기존 로그 분석으로 돌아가야 한다. 이 동작을 P01과 함께 확인한다.

## 8. 아직 확인되지 않은 것

| ID | 항목 | 영향 | 확인 전 가정 |
|---|---|---|---|
| U1 | "그룹 스킬 독립 구현"의 의미와 담당 | 연결 파일, 배포와 유지보수 주체 | 별도 그룹 스킬로 신규 구현 |
| U2 | crash report의 형식. 텍스트인지, 실패 조건·값·CP Time·cell이 들어 있는지 | 역추적 시작점의 정확도 | 텍스트이며 일부 값은 없을 수 있음 |
| U3 | last min trace의 원본. 덤프에서 SDM을 꺼내는지, 이미 SDM인지 | `trace_source`의 형식 | 둘 다 지원 |
| U4 | SDM 추출 시간, 중간부터 이어 할 수 있는지, 파일 크기 | 호출 제한, 총 한도, 크기 상한 | 300초를 넘을 수 있음 |
| U5 | 추출 도구의 실행 환경. Windows 또는 Linux | 프로세스 종료, 경로 검사 | 둘 다 시험 |
| U6 | 활성 Issue Analyzer 버전과 사내 수정 파일 | 적용 시점 | 통합 완료 후 적용 |
| U7 | 정상 절차 자료, 1분 이전 로그의 확보 가능 여부 | 시나리오 원인 판정 범위 | 없으면 미확인 |

## 9. 업무 GPT 전달용 프롬프트

> 이 인계서 r0003의 §2~§4를 사내 crash 그룹 스킬 관점에서 검토해줘. 구현은 하지 말고 설계만 검토해. 먼저 §8의 U1~U7을 읽기 전용으로 확인하고, 확인하지 못한 항목은 UNKNOWN으로 남겨. 다음으로 §3 계약으로 crash report와 last min trace의 결과를 모두 표현할 수 있는지, 부분 성공과 `RUNNING` 재개를 그룹 스킬이 지원할 수 있는지, §4.3의 V1~V9를 통과하는 산출물을 만들 수 있는지 판정해. 맞지 않는 부분은 변경할 필드와 이유를 적어. 그룹 스킬은 SDM 파일까지만 만들고 SDM 변환과 원인 판정은 하지 않게 해. 사내 코드, crash report 원문, 로그, 내부 경로와 도구 이름은 외부로 보내지 마. 결과는 아래 양식으로 40줄 이내로 회신해.

- WORK/REV, U1~U7: 답 / UNKNOWN / 확인 방법
- 계약 §3: ACCEPT 또는 CHANGE, 변경 필드와 이유
- 채널별 지원 여부: `COMPLETE`, `PARTIAL`, `RUNNING`, `FAILED`
- 실측값: 추출 시간, SDM 크기, 줄 수. 없으면 NOT_RUN
- V1~V9 충족 가능 여부와 추가로 필요한 검사
- 코어 변경안 C0~C6에 대한 의견
- BLOCKER 한 줄, NEXT_ACTION 한 가지와 담당

## 10. 확인 범위

공개 v0.11.61 코드를 읽고 Linux에서 합성 입력으로 §5의 근거 표를 확인했다. 그중 변환 실패 시 `analyze`가 종료되는 동작은 코드로 확인했다. 설계한 계약과 변경안은 구현하거나 시험하지 않았다. 사내 그룹 스킬, 실제 crash report와 trace, Windows 동작, 독립 리뷰는 NOT_RUN이다. 이 문서의 게시는 구현 승인이나 사내 실행을 뜻하지 않는다.
