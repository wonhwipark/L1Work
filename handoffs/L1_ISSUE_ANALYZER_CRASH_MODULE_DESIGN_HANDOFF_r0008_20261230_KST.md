# Issue Analyzer 사내 SDM·crash 독립 모듈 계약 및 코어 변경 설계

r0008 · 2026-12-30 KST · ISSUE-ANALYZER-20261114-001
업무 GPT, 공개 코어 개발 담당 공용 설계 · **설계 방향 동의, 구현 보류**

**r0008 개정:** U10과 U11에 대한 사용자 답을 반영했다. 이 문서만으로 진행하며 [r0007](L1_ISSUE_ANALYZER_CRASH_MODULE_DESIGN_HANDOFF_r0007_20261230_KST.md) 이하는 이력으로 둔다.

| 항목 | 사용자 답 | 설계 반영 |
|---|---|---|
| U10 그룹 스킬 코드 사용 | 모두 확인할 수 있고 필요한 것은 복사해 올 수 있음 | crash 모듈 안으로 복사해 전용 코드로 관리한다. 실행 의존성 금지는 그대로다(§3.1 I3) |
| U11 정상 로그, 절차 문서, 1분 이전 로그 | 없음 | 필수 입력이 아니다. 모듈 설계, 계약, 구현의 선행 조건에서 뺐다. 원인 판정 범위에만 영향을 준다(§6.1) |

**r0007에서 반영한 사내 Job 결과**

사내 결과(`JOB-20261230-IA-CRASH-QUESTIONS-01`): `A: 1-1 2-3 3-0 4-3 5-0 6-23 7-3 8-2 9-0 10-0 11-0 12-0 CK=7`, `E: 2 1 0 2 0 2 1 2 0 0 0 0 CK=0`, `T: 46 17`. 검산이 맞다.

| 확인된 것 | 근거 | 설계 반영 |
|---|---|---|
| `sdm2-parser`에서 버전을 확인할 방법을 찾지 못함 | 코드 구조로 확인 | 버전 대신 파일 해시로 구분한다(§3.1 S4, S5) |
| `convert.py`에 필터 옵션이 있음 | 코드 구조로 확인. 이 옵션이 KFLT인지는 확인 필요 | 전체 TXT와 필터 TXT를 따로 변환한다(§4.6) |
| 심볼을 주지 않아도 경고 없이 변환하는 것으로 보임 | 단서. 사람 확인 필요 | 심볼 없는 결과를 따로 표시한다(§4.6, §6.4) |
| 결과에 영향을 주는 설정이 있으나 전체 목록이 없음 | 단서 | 연동부가 목록을 만들고, 모르면 재사용하지 않는다(§4.2) |
| CP Time 단위 정보가 형식 문서와 코드에 있음 | 단서 | 두 곳이 일치할 때만 근거로 쓴다(§5.2) |
| QB는 빌드 식별자 | 단서 | 기존 가정 유지(§5.1) |
| 끝난 SDM 변환 46건 중 가장 긴 것이 17초 | 기록된 시각 | 300초 위험은 추출 단계에서 따로 잰다(§7) |

crash report 내용, split-set 순번, 추출 시간, 유실 정보는 아직 모른다(§10).

## 1. 확정 사항과 현재 상태

- 콜스택, 유형, 실패 조건은 crash report에서 읽는다.
- last min trace는 crash 모듈이 SDM으로 추출하고, SDM 모듈이 TXT로 변환한다. 변환 뒤의 추출, 대조, 판정, 보고서는 기존 Issue Analyzer pipeline을 재사용한다.
- SDM 모듈은 `sdm2-parser`를 호출하는 연동부다. parser 자체를 새로 만들거나 복사하지 않는다. crash와 관계없는 일반 SDM 분석에도 쓴다.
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
| crash 모듈 · `last_min_trace` 채널 | SDM을 꺼낼 원본 | split-set을 이루는 원본 SDM 파일과 해시 | 산출물 검증 후 SDM 모듈에 전달 |
| SDM 모듈 | 사용자 SDM 또는 위 split-set, 심볼, manifest | 전체 TXT, 사용한 심볼, 시계, split-set과 필터 정보를 포함한 coverage | TXT와 선언값 검증 후 기존 분석 단계로 전달 |

1. **S0_CRASH_INTAKE (신규):** 기존 `S1_LOG_PREP` 앞에서 입력을 고정하고 crash 모듈의 채널을 따로 호출한다. 결과와 산출물을 검증한다.
2. **SDM 변환 (기존 단계의 연결부 확장):** 검증된 SDM 파일이나 split-set을 SDM 모듈에 넘긴다.
3. **기존 단계:** 검증된 TXT로 추출, 지식 조회, 코드 확인, 대조를 진행한다.
4. **결합:** 빌드, 시계, 대상이 맞을 때만 crash 시각을 trace 위에 놓고 앞선 시나리오를 확인한다.
5. **판정과 보고서:** 확보한 채널과 계약 검증 결과에 따라 판정 범위를 정한다.

| 책임 | crash 모듈 | SDM 모듈 | 공개 코어 |
|---|---|---|---|
| crash report와 콜스택 해석 | 담당 | 하지 않음 | 관여하지 않음 |
| 덤프에서 SDM 파일 꺼내기 | 담당 | 하지 않음 | 관여하지 않음 |
| `sdm2-parser` 호출, 인자 구성, 심볼과 manifest 전달 | 하지 않음 | 담당 | 사용자가 지정한 경로만 전달 |
| SDM 해석 | 하지 않음 | `sdm2-parser`에 맡김 | 관여하지 않음 |
| split-set 구성과 순서 | 원본에 기록된 묶음과 순번만 제공 | 검증하고 하나의 TXT로 연결 | 선언값을 TXT와 비교 |
| keyword filtering | 원본이 이미 걸러졌는지만 표시 | 적용 여부와 조건 기록 | 걸러진 로그의 판정 범위 제한 |
| 시계, coverage | 하지 않음 | 담당 | 선언값을 TXT와 비교 |
| 사내 형식과 도구 정보 | 자기 폴더에만 둠 | 자기 폴더에만 둠 | 포함하지 않음 |
| 시간 제한, 프로세스 종료, 해시와 경로 검증, 결과 재사용 | 하지 않음 | 하지 않음 | 담당 |
| 로그 분석, 원인, 등급, 담당, 보고서 | 하지 않음 | 하지 않음 | 담당 |

- trace 원본이 이미 `.sdm`이면 crash 모듈을 부르지 않고 SDM 모듈로 바로 넘긴다.
- `--log-input`을 함께 주면 그 로그를 분석에 쓴다. 두 로그를 합치지 않는다.

## 3. 독립성과 갱신 충돌 방지

### 3.1 그룹 스킬 의존성 범위

| ID | 규칙 |
|---|---|
| I1 | 그룹 스킬의 코드를 import하거나 실행하지 않는다. 명령, `skillsilent` 호출, 상대 경로, 심볼릭 링크를 모두 포함한다 |
| I2 | 그룹 스킬의 설정, 캐시, 출력, 환경 변수를 읽지 않는다 |
| I3 | 필요한 기능은 provider 안에 전용으로 구현한다. 그룹 스킬 코드를 복사해 와도 된다(사용자 확인). 복사한 코드는 모듈 폴더 안에 두고, 그룹 스킬을 가리키는 import, 경로, 설정 참조를 모두 없앤다. 그룹 스킬이 바뀌어도 자동으로 따라가지 않는다. 복사한 기능, 원본 버전이나 해시, 바꾼 내용을 사내 `PROVENANCE.md`에 남긴다. 복사한 코드는 외부에 게시하지 않는다. `sdm2-parser`는 복사하지 않고 S1~S6을 따른다 |
| I4 | 심볼 해석기 같은 외부 도구가 꼭 필요하면 이름, 버전, 해시, 위치를 provider 설정에 선언한다. 그룹 스킬 폴더 안의 도구를 가리키지 않는다 |
| I5 | 그룹 스킬이 없거나 바뀐 환경에서도 결과가 같아야 한다 |

crash 모듈에는 I1~I5를 모두 적용한다. SDM 모듈은 사용자 결정에 따라 `sdm2-parser` 하나만 예외로 호출하며 아래 규칙을 따른다.

| ID | `sdm2-parser` 연동 규칙 |
|---|---|
| S1 | 공개된 실행 진입점(`convert.py`)만 별도 프로세스로 호출한다. 내부 모듈을 import하거나 내부 설정, 캐시, 임시 파일을 읽지 않는다 |
| S2 | `sdm2-parser`의 파일을 고치거나 모듈 안에 복사하지 않는다 |
| S3 | 위치, 심볼 인자, 필터 인자는 SDM 모듈의 설정에서만 관리한다. 공개 코어에는 넣지 않는다 |
| S4 | 실행 진입점과 필수 부속 파일의 해시를 `tool_digest`에 넣는다. 버전을 확인할 방법이 없으므로 버전은 `null`로 두고 해시로만 구분한다. 해시가 바뀌면 이전 TXT를 재사용하지 않는다 |
| S5 | 모듈은 시험을 마친 parser의 해시를 기록한다. 다른 해시면 필요한 인자가 있는지 확인하고, 있으면 변환하되 `parser_verified: false`로 표시한다. 없으면 `PARSER_INCOMPATIBLE`로 멈춘다 |
| S6 | parser가 없거나 실패하면 다른 parser로 바꾸지 않고 이유를 돌려준다 |

`parser_verified: false`인 결과는 분석에 쓸 수 있지만 원인을 확정하는 유일한 근거로 쓰지 않는다. 계약 시험을 통과한 뒤 그 해시를 검증 목록에 추가한다.

### 3.2 위치와 구성

- provider는 코어 밖의 `IA_PROVIDER_HOME`에 둔다. 기본 위치는 사용자 홈의 `.issue-analyzer/providers/`다. 코어의 `scripts/`나 다른 폴더에는 파일을 추가하지 않는다.
- 진입 파일은 하나이고 나머지 모듈은 전용 하위 폴더에 둔다. `python -I`로 실행되면 옆 파일을 자동으로 import할 수 없으므로 진입 파일이 자기 폴더를 명시해 불러온다.
- 코어는 진입 파일의 해시만 확인한다. provider는 전체 파일의 해시 목록을 갖고, 진입 파일에 그 목록의 해시를 넣는다. 실행할 때마다 목록을 확인하고 다르면 해석하지 않고 종료한다. 이렇게 하면 진입 파일 해시 하나로 전체를 고정할 수 있다.
- crash 모듈과 SDM 모듈은 폴더, 진입 파일, 설정, 해시 목록, 버전을 각각 둔다. 한쪽을 바꾸거나 되돌려도 다른 쪽에 영향이 없어야 한다. 같은 기능이 필요하면 각자 구현한다.
- 두 모듈의 버전, 백업, 배포는 코어와 따로 관리한다.
- 코어의 `data/config/sdm_parser.json`은 SDM 모듈을 등록하지 않은 사용자를 위해 남긴다. 등록한 환경에서는 `sdm2-parser` 호출 설정을 SDM 모듈에서만 관리해 두 설정이 어긋나지 않게 한다.

### 3.3 버전 호환

| 상황 | 처리 |
|---|---|
| 코어만 새 버전으로 바뀜 | provider 파일과 `providers.json`을 건드리지 않는다. 설치 후 `describe`로 계약 버전을 확인한다 |
| 계약에 선택 필드 추가 | `ia-crash/1`을 유지한다. 모르는 필드는 무시하고 기록한다 |
| 필수 필드나 의미 변경 | `ia-crash/2`로 올린다. 코어는 직전 버전도 함께 지원한다 |
| crash 모듈과 공통 버전이 없음 | crash 채널만 `PROVIDER_INCOMPATIBLE`로 끄고 기존 로그 분석은 계속한다 |
| SDM 모듈과 공통 버전이 없음 | 전환 기간에는 v1로 호출하고 상태에 `COMPAT_V1`을 표시한다. 전환이 끝나면 v1로 내려가지 않고 `PROVIDER_INCOMPATIBLE`로 멈춘다. 이미 만든 TXT 입력은 계속 쓸 수 있다 |
| provider만 새 버전으로 바뀜 | 기존 어댑터 등록 절차로 시험한 뒤 바꾼다. 실패하면 이전 등록을 유지한다 |

격리 환경에서 v0.11.60을 v0.11.61로 갱신했을 때 기본 위치의 provider 파일은 바뀌지 않았다. 사내 문서도 코어 폴더에 추가하지 않는다. 문서 하나만 추가돼도 다음 갱신이 막힌다.

## 4. 호출 계약 (r0008 초안)

§4.1~§4.5는 crash 모듈의 `ia-crash/1`, §4.6은 SDM 모듈의 `ia-sdm/2`다. 심볼과 필터에 쓰는 인자 이름은 이 문서에 넣지 않는다.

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
| `tool_digest` | 결과에 영향을 주는 도구마다 역할, 버전(없으면 `null`), 실행 파일과 필수 부속 파일의 해시를 모아 정렬한 뒤 계산한 해시 |
| `config_digest` | 결과에 영향을 주는 유효 설정값을 정렬한 뒤 계산한 해시. 기본값도 포함 |

- 설정이 가리키는 파일은 경로가 아니라 내용의 해시로 넣는다. 토큰과 비밀번호, 제한 시간, 로그 위치처럼 결과와 무관하거나 민감한 값은 넣지 않는다.
- 도구나 부속 파일의 해시를 구할 수 없으면 `tool_digest`를 `null`로 돌려준다. 이때 분석은 할 수 있지만 이전 결과를 재사용하지 않는다. `config_digest`도 같다.
- 응답의 두 digest는 요청과 같아야 한다. 실행 도중 도구나 설정이 바뀌면 결과를 거절한다.
- 설정 목록이 문서로 없는 도구는 모듈이 직접 만든다. 실행 인자, 읽는 설정 파일, 환경 변수를 코드에서 찾아 적는다. 목록이 완전한지 확인하기 전에는 `config_digest`를 `null`로 둔다.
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

crash 모듈은 SDM 파일을 꺼내기만 한다. 순서, 시계, coverage는 SDM 모듈이 확인한다. trace가 여러 파일로 나뉘어 있으면 하나의 split-set으로 묶는다.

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
  "split_set": {"id": "SET-1", "expected": 2, "id_source": "TRACE_HEADER"},
  "source_filter": "NONE",
  "evidence": [],
  "artifacts": [
    {"id": "A1", "kind": "TRACE", "sequence_hint": 1, "format": "SDM", "path": "artifacts/trace_1.sdm",
     "size_bytes": 5000000, "sha256": "<파일 해시>", "source": {"input": "trace_source", "sha256": "<입력 해시>"}},
    {"id": "A2", "kind": "TRACE", "sequence_hint": 2, "format": "SDM", "path": "artifacts/trace_2.sdm",
     "size_bytes": 4000000, "sha256": "<파일 해시>", "source": {"input": "trace_source", "sha256": "<입력 해시>"}}
  ]
}
```

- 나뉘지 않은 trace는 `split_set`을 `null`로 두고 산출물 하나만 준다.
- `split_set.id`와 `sequence_hint`는 원본에 기록된 경우에만 쓴다. 파일명에서 추정하지 않는다. 예상 파일 수를 모르면 `expected`는 `null`이다.
- 일부 파일만 꺼냈으면 `PARTIAL`이며 빠진 순번을 `missing`에 적는다.
- `source_filter`는 원본 trace가 이미 키워드로 걸러졌는지를 뜻하며 `NONE`, `KEYWORD`, `UNKNOWN`이다. crash 모듈은 직접 필터링하지 않는다.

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

최종 목표는 v2다. 코어에 이미 있는 `sdm` 어댑터를 v1로 부르며, v2가 준비되기 전 심볼 문제를 먼저 해결하는 데만 쓴다. v0.11.60과 v0.11.61 모두 코어를 바꾸지 않고 v1 모듈에서 별도의 `convert.py`에 심볼을 전달할 수 있음을 합성 시험으로 확인했다.

| 항목 | v1 (임시 호환) | v2 `ia-sdm/2` (최종) |
|---|---|---|
| 심볼과 manifest | 모듈 설정에 지정 | 사용자가 지정한 값과 해시를 요청에 포함 |
| 변경 감지 | 모듈 설정이나 `sdm2-parser`만 바뀌면 이전 TXT를 재사용함(시험으로 확인). 등록 버전을 올려야 다시 변환 | `tool_digest`와 `config_digest`로 감지 |
| 입력 | SDM 파일 1개. split-set은 지원하지 않음 | 파일 1개 또는 split-set 1개 |
| 필터 | 적용 여부를 전달할 수 없으므로 필터 없이 변환 | 적용 여부, 단계, 조건의 해시 전달 |
| 결과 | TXT 1개 | 전체 TXT, 선택적인 필터 TXT, 심볼, 시계, coverage |
| 실패 이유 | 종료 코드만 전달 | 오류 코드와 빠진 항목 |

**전환 규칙**

1. **v1 임시 연결:** 모듈의 진입 파일 하나가 두 방식을 모두 지원한다. 입력과 출력 경로가 인자로 오면 v1, stdin으로 JSON이 오면 v2로 동작한다. v1에는 새 기능을 추가하지 않는다.
2. **v2 전환:** 등록 정보에 `contract: "ia-sdm/2"`를 적는다. 현재 두 버전은 이 필드를 무시하고 v1로 호출하는 것을 확인했다. 새 코어는 이 필드와 `describe` 결과가 모두 맞을 때 v2를 쓴다.
3. **비교:** 같은 단일 SDM, 심볼, parser로 v1과 v2의 전체 TXT가 같은지 사내 실제 자료로 확인한다. 이어서 split-set과 필터 시험을 한다.
4. **v1 종료:** §8의 P23~P40을 통과하고, v2로 되돌리기 시험까지 마친 뒤 사용자가 승인하면 모듈에서 v1 진입을 제거한다. 그 뒤에는 v1로 자동 전환하지 않는다.

- v1 결과의 심볼, 시계, 필터, coverage는 코어에서 `UNKNOWN`으로 둔다. v1 모듈은 split-set의 일부로 확인된 파일을 받으면 정상 TXT처럼 돌려주지 않고 실패한다. 옆에 있는 파일을 스스로 찾아 붙이지 않는다.
- 공개 코어의 v1 지원을 없애는 일은 다른 사용자에게도 영향을 주므로 모듈의 v1 종료와 별개로 결정한다.
- 기존 TXT 입력과, 사용자가 한 번만 쓰려고 변환기를 직접 지정하는 방법은 그대로 둔다.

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
    "traces": [
      {"id": "A1", "sequence_hint": 1, "path": "<절대 경로>", "size_bytes": 5000000, "sha256": "<해시>"},
      {"id": "A2", "sequence_hint": 2, "path": "<절대 경로>", "size_bytes": 4000000, "sha256": "<해시>"}
    ],
    "split_set": {"id": "SET-1", "expected": 2, "id_source": "TRACE_HEADER"},
    "source_filter": "NONE",
    "symbol": {"path": "<절대 경로>", "size_bytes": 100000, "sha256": "<해시>"},
    "manifest": null
  },
  "requested": {"start": null, "end": null, "log_sources": [], "filtered_text": true},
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
  "parser": {"role": "sdm2-parser", "version": null, "sha256": "<해시>", "parser_verified": true},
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
    "split_set": {
      "status": "COMPLETE", "id": "SET-1", "expected": 2, "present": 2, "order_verified": true,
      "members": [
        {"id": "A1", "sequence": 1, "status": "PRESENT", "start": "30500", "end": "60000", "epoch_id": "BOOT-1", "lines": {"start": 1, "end": 5000}},
        {"id": "A2", "sequence": 2, "status": "PRESENT", "start": "60000", "end": "90000", "epoch_id": "BOOT-1", "lines": {"start": 5001, "end": 9300}}
      ]
    },
    "content": {"status": "FULL", "source_filter": "NONE", "convert_filter": "NONE"}
  },
  "artifacts": [
    {"id": "T1", "kind": "LOG_TEXT", "format": "TXT", "encoding": "utf-8", "path": "artifacts/full.txt",
     "size_bytes": 900000, "sha256": "<파일 해시>"},
    {"id": "T2", "kind": "LOG_TEXT_FILTERED", "format": "TXT", "encoding": "utf-8", "path": "artifacts/kflt.txt",
     "size_bytes": 60000, "sha256": "<파일 해시>",
     "filter": {"type": "KEYWORD", "derived_from": "T1", "rule_sha256": "<키워드와 옵션의 해시>", "keyword_count": 24,
                "match": "SUBSTRING", "case_sensitive": false, "context_lines": 0, "lines_in": 9300, "lines_out": 410}}
  ]
}
```

- `op`는 `describe`와 `convert`다. 봉투, 시간 제한, 상태와 오류 코드, `job_key`의 구성 원칙은 `ia-crash/1`과 같다. `job_key`의 입력에는 모든 trace 파일, split-set 정보, 심볼, manifest의 해시와 `requested`를 넣는다.
- **심볼:** 사용자가 지정한 심볼이 모듈 설정보다 우선한다. `used: true`는 실제 parser에 전달된 경우에만 쓴다. 지정한 심볼을 쓸 수 없으면 무시하지 않고 `SYMBOL_UNSUPPORTED`나 `SYMBOL_NOT_FOUND`로 실패한다. 두 코드는 재시도하지 않는다.
- **심볼 없음:** parser가 심볼 없이도 경고 없이 변환할 수 있으므로 모듈이 직접 확인한다. 심볼을 지정하지 않았으면 parser의 기본 심볼을 추측하지 않고 `symbol.used: false`, `match: "UNKNOWN"`으로 적는다. 변환은 하되 `missing`에 `SYMBOL`을 넣고, 심볼로 해석되는 값은 원인 확정에 쓰지 않는다.
- **심볼 불일치:** QB가 다르면 변환하지 않고 `BUILD_MISMATCH`로 실패한다. QB를 읽지 못하면 변환은 하되 `match: "UNKNOWN"`으로 두고 심볼로 해석된 값은 원인 확정에 쓰지 않는다. 판정 기준은 §5.1과 같다.
- **parser 설정:** `sdm2-parser`의 위치, 인자 이름, 운영체제별 차이는 모듈 안에서만 관리한다. 영향을 주는 값은 모두 `config_digest`에 들어간다.
- **전체 TXT:** `LOG_TEXT`는 반드시 하나이며 분석의 기준이다. split-set은 검증된 순서대로 이어 쓰고 파일마다 줄 범위를 `lines`에 적는다. 원문에 없는 경계 줄을 넣지 않는다.
- **두 번 변환:** 필터는 `convert.py`의 옵션으로 적용한다. 전체 TXT는 필터 옵션 없이, 필터 TXT는 같은 SDM과 심볼에 필터 옵션을 넣어 따로 만든다. 옵션을 주지 않아도 기본 필터가 걸리는지 먼저 확인하고, 끌 수 없으면 `convert_filter`를 `KEYWORD`로 적는다.
- **필터 TXT:** `LOG_TEXT_FILTERED`는 요청했을 때만 추가로 준다. `derived_from`은 같은 입력으로 만든 전체 TXT를 뜻한다. 만들지 못해도 전체 TXT가 있으면 분석을 계속한다. 자세한 규칙은 §5.3에 있다.
- **split-set 자동 구성 금지:** 폴더를 받았을 때 같은 묶음이라는 기록이 있을 때만 묶는다. 이름이 비슷하다는 이유로 묶지 않는다. 서로 다른 split-set은 한 번에 변환하지 않는다.
- 이 계약에서 추가하는 오류 코드는 `SYMBOL_UNSUPPORTED`, `SYMBOL_NOT_FOUND`, `BUILD_MISMATCH`, `PARSER_INCOMPATIBLE`, `SPLIT_SET_INVALID`이며 모두 재시도하지 않는다.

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
- 형식 문서와 parser 코드 양쪽에 단위 정보가 있으므로 둘을 대조한다. 일치하면 `FORMAT_SPEC`으로 적고 문서와 코드 위치를 사내에 남긴다. 다르거나 한쪽만 있으면 `UNKNOWN`이다. epoch와 되돌아가는 비트 수는 따로 확인한다.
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
| `split_set` | 나뉜 파일이 모두 있고 순서대로 이어지는지 |
| `content` | 그 구간의 로그가 키워드로 걸러지지 않고 남아 있는지 |
| `status` | 시간과 split-set이 모두 확인되고 유실이 없으며 `content.status`가 `FULL`일 때만 `FULL`이다. 일부가 빠지면 `PARTIAL`, 확인할 수 없으면 `UNKNOWN` |

**split-set과 KFLT의 구분**

| | split-set | KFLT (keyword filtering) |
|---|---|---|
| 의미 | 하나의 trace를 여러 파일로 나눈 묶음 | 지정한 키워드에 맞는 로그만 남긴 결과 |
| 빠질 수 있는 것 | 파일 하나가 맡은 **시간 구간 전체** | 모든 시간에 걸쳐 **키워드에 맞지 않는 로그** |
| 확인할 것 | 묶음, 예상 수, 순서, 경계, epoch | 적용 단계, 키워드 조건, 걸러진 양 |
| 해결 방법 | 빠진 파일 확보 | 필터 없이 다시 추출하거나 변환 |

두 항목은 서로 독립적이다. split-set의 각 파일이 걸러져 있을 수도 있고, 나뉘지 않은 trace가 걸러져 있을 수도 있다. KFLT 결과는 split-set의 구성 파일이 아니며 빠진 파일을 대신하지 않는다.

**split-set 규칙**

| 필드 | 규칙 |
|---|---|
| `status` | `NOT_SPLIT`, `COMPLETE`, `INCOMPLETE`, `UNKNOWN`. 예상 수를 모르면 마지막 파일이라는 기록이 없는 한 `UNKNOWN` |
| `order_verified` | 원본의 순번과 CP Time, epoch가 서로 맞을 때만 `true` |
| `members` | 파일별 순번, 시작과 끝, epoch, TXT의 줄 범위, 상태(`PRESENT`, `MISSING`, `CORRUPT`) |

- 빠지거나 손상된 파일의 구간은 `gaps`에도 넣는다. 시간을 모르면 앞뒤 파일의 경계만 적는다.
- 순서를 확인할 수 없거나 다른 묶음의 파일이 섞이면 이어 붙이지 않고 `SPLIT_SET_INVALID`로 실패한다. 빠진 파일이 있어도 나머지의 순서가 확인되면 `PARTIAL`로 이어 쓰고 경계를 표시한다.
- 경계가 겹쳐도 원문을 지우지 않는다. 같은 원본 기록으로 확인된 줄만 한 번으로 세며, 확인할 수 없으면 반복 이상의 근거로 쓰지 않는다.
- 시나리오가 두 파일에 걸치는 것은 정상이다. 경계 자체를 이탈이나 유실로 판정하지 않는다. crash 뒤 재부팅한 구간은 epoch가 다르므로 이전 파일과 이어 붙이지 않는다.

**KFLT 규칙**

| 필드 | 규칙 |
|---|---|
| `source_filter` | SDM을 만들거나 꺼낼 때 이미 걸러졌는지. `NONE`, `KEYWORD`, `UNKNOWN` |
| `convert_filter` | 전체 TXT를 만들 때 걸러졌는지. 정상은 `NONE` |
| `content.status` | 둘 다 `NONE`이면 `FULL`, 하나라도 `KEYWORD`면 `FILTERED`, 그 밖에는 `UNKNOWN` |
| `filter` | 키워드 조건의 해시와 수, 일치 방식, 대소문자, 앞뒤로 남긴 줄 수, 전후 줄 수. 원본이 걸러진 경우에는 아는 값만 `content.filter`에 적고 모르면 `null` |

- 기본은 필터 없는 전체 TXT다. KFLT 결과는 빠른 검색과 시작점 찾기에만 쓰고, 찾은 줄은 전체 TXT에서 다시 확인해 인용한다.
- KFLT 결과에 **있는** 로그는 근거로 쓸 수 있다. **없는** 로그는 발생하지 않았다는 근거로 쓰지 않는다. 전체 TXT에서 다시 확인한다.
- 전체 TXT를 얻을 수 없고 걸러진 로그만 있으면 분석은 계속하되 `content.status`를 `FILTERED`로 두고 원인은 후보까지만 제시한다. 필요한 키워드 또는 필터 없는 로그를 요청한다.
- 예외로 그 메시지가 남도록 키워드가 지정돼 있고, 정상 발생 때 실제로 남는 것을 확인했으며, 해당 시간이 빠짐없이 확보됐으면 누락 판정에 쓸 수 있다.
- 걸러진 로그에서는 옆줄이 실제 바로 다음 이벤트가 아닐 수 있다. 줄 간격으로 근접 여부를 판단하지 않고 CP Time을 쓴다.
- 실제 키워드는 사내 자료로 취급한다. 결과와 외부 회신에는 해시와 개수만 적는다. 키워드나 옵션이 바뀌면 `config_digest`가 바뀐다.
- 코어의 기존 로그 추출도 키워드로 줄을 고르지만 KFLT와 다른 단계다. 코어의 추출 결과를 KFLT로 기록하지 않는다.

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

**정상 로그, 절차 문서, 1분 이전 로그가 없을 때.** 분석을 멈추거나 실패로 처리하지 않는다. 기대 절차는 코드와 기존 지식에서 확인한다.

- 첫 이탈이 확보한 trace 안에 있고 코드나 기존 지식으로 기대 절차가 확인되면 위 표의 기준을 그대로 적용한다.
- 첫 이탈이 trace보다 앞에 있거나 기대 절차를 확인할 수 없으면 원인은 후보까지만 제시하고, 이유와 추가로 필요한 로그를 적는다.

### 6.2 산출물과 계약 검증

| ID | 검사 | 실패 시 |
|---|---|---|
| V1 | `job_key`, 입력 해시, `tool_digest`, `config_digest`가 현재 작업과 같음 | 채널 거절 |
| V2 | 경로가 `exchange_dir` 안의 상대 경로이며 `..`, 심볼릭 링크, 정션이 아님 | 산출물 거절 |
| V3 | 임시 파일명이 아니고 `kind`와 `format`이 허용 목록에 있음 | 산출물 거절 |
| V4 | 비어 있지 않고 크기 상한 이내. 상한은 실측 후 정함 | 산출물 거절 |
| V5 | 코어가 계산한 크기와 SHA-256이 같고 계산 중 바뀌지 않음 | 산출물 거절 |
| V6 | QB와 AXF 판정이 §5.1을 따름 | 심볼 제외, 결합 또는 확정 금지 |
| V7 | SDM 변환이 기록한 모든 trace 파일의 입력 해시가 V5와 같음 | 변환 결과 사용 금지 |
| V8 | 변환된 TXT가 기존 인코딩, 크기, 완료 표식, 변경 검사를 통과 | 변환만 재시도 |
| V9 | crash report 인용이 원문이나 텍스트 사본의 해당 줄과 같음 | 그 근거와 값 제외 |
| V10 | 단위, epoch, 근거, 시각 범위가 §5.2를 따름 | 결합하지 않음 |
| V11 | coverage, split-set, 필터 선언이 필수 필드를 갖추고 서로 맞으며 변환된 TXT와도 맞음 | `UNKNOWN`으로 낮춤 |
| V12 | 프레임의 `index`가 빠짐없고 `resolution`과 값이 서로 맞음 | 맞지 않는 프레임을 `UNKNOWN`으로 처리 |
| V13 | SDM 모듈이 보고한 심볼과 manifest의 해시가 요청과 같고, 지정한 심볼이 실제 사용됨 | 변환 결과 사용 금지 |
| V14 | 필터 TXT의 종류가 구분돼 있고 `derived_from`이 전체 TXT를 가리킴 | 필터 TXT만 제외 |
| V15 | 필터 TXT의 모든 로그 줄이 전체 TXT에도 있음 | 필터 TXT만 제외하고 이유 표시 |

산출물이 거절돼도 다른 채널은 계속 쓴다. 같은 파일로 자동 재시도하지 않는다. 해시는 파일이 바뀌지 않았음을 확인할 뿐 내용이 맞다는 증거가 아니다. `exchange_dir`에는 업무 자료가 들어가므로 기존 실행 폴더의 접근 권한과 보관 규칙을 따른다.

### 6.3 코어 변경안 (구현 보류)

| 작업 | 대상 (`scripts/`) | 변경 |
|---|---|---|
| C0 역추적 결함 | `ia_diff.py`, `ia_log_anchor.py`, `ia_pipeline.py` | 상관 키 절차의 `NameError` 수정, crash에 가까운 회차부터 확인, 시나리오 단위 문맥, 로그 끝부분 검사 |
| C1 provider 호출 | `site_providers.py`, `adapter_config.py`, `adapter_intent.py` | `crash` 종류, `describe` 버전 확인, 응답 형식 검사, 시간 초과 시 하위 프로세스까지 종료 |
| C2 채널 상태와 검증 | 신규 `ia_crash.py` | `job_key`, `crash_state.json`, 부분 성공, V1~V7, V9~V12 |
| C3 입력과 단계 | `ia_pipeline.py`, `skillsilent/policy.json`, `skillsilent/contract.json` | `--crash-report`, `--crash-axf`, `--crash-source`, `S0_CRASH_INTAKE`, `--crash-retry <채널>`, `--crash-unavailable` |
| C4 SDM 연결 | `ia_pipeline.py`, `ia_conversion.py` | 검증된 SDM 파일과 split-set 정보를 SDM 모듈에 전달, TXT와 선언값 검증, 변환 실패 시 crash report만으로 진행 |
| C5 근거와 판정 | `evidence_check.py`, `ia_diff.py`, `ia_pipeline.py`, `ia_render.py` | crash report 인용 대조, 시계, split-set, 필터에 따른 판정 제한, 첫 이탈 기준 담당 판정, 보고서 표시 |
| C6 시험과 문서 | `tests/`, `examples/`, `PROVIDERS.md` | 모의 provider, §8 시험, 연결 안내 |
| C7 심볼 전달 결함 | `ia_conversion.py`, `ia_pipeline.py` | §6.4. SDM 모듈을 쓰지 않는 환경에서도 지정한 심볼이 조용히 무시되지 않게 함 |
| C8 SDM 모듈 연결 | `site_providers.py`, `adapter_config.py`, `ia_conversion.py`, `PROVIDERS.md` | `ia-sdm/2` 호출과 `describe`, 심볼·manifest·split-set·필터 정보 전달, digest로 재사용 판단, 전환 기간의 v1 호환 |

기존 `ia_conversion.py`의 파일 지문, 원자적 저장, 하위 프로세스 종료, 결과 재사용을 재사용한다. 기존 `sdm`(v1), `knowledge`, `trace` 계약과 등급 체계, 과거 보고서 읽기는 바꾸지 않는다. SDM 모듈을 등록하지 않은 환경에서는 기존 SDM 변환기 선택을 그대로 쓴다.

| v0.11.61에서 확인한 동작 | 반영 |
|---|---|
| JSON 어댑터가 시간 초과되면 진입 프로그램만 종료되고 하위 프로그램은 계속 실행됨 | C1 |
| 진입 파일이 아닌 provider 파일이 바뀌어도 코어가 감지하지 못함 | §3.2의 해시 목록 |
| `convert.py` 방식의 SDM 변환에 심볼 경로가 전달되지 않음. v0.11.60도 같음 | C7 |
| SDM 어댑터의 설정이나 그 어댑터가 호출하는 `sdm2-parser`만 바꾸면 이전 TXT를 재사용함. 등록 버전을 올리면 다시 변환함 | C8, 전환 전에는 등록 버전 변경 |
| SDM 파일 여러 개가 든 폴더는 `AMBIGUOUS_FOLDER`로 멈춤 | C4, C8 |
| 로그가 이미 걸러졌는지를 기록하거나 판정에 반영하는 항목이 없음 | C5, C8 |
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
| 임시 해결 | SDM 모듈이 v1로 심볼을 `sdm2-parser`에 전달한다. 심볼, 설정, `sdm2-parser`가 바뀔 때마다 모듈의 등록 버전을 올린다 | 없음 |
| 최종 해결 | `ia-sdm/2`로 사용자가 지정한 심볼, 해시, 실제 사용 여부까지 확인하고 변경을 자동으로 감지한다 | C8 |

**기존 결과 영향.** 사내 `convert.py`는 심볼이 없어도 경고 없이 변환하는 것으로 보인다. 그렇다면 v0.11.60에서 이 경로로 변환한 결과는 심볼을 지정했더라도 심볼 없이, 또는 parser의 기본 심볼로 만들어졌을 수 있다. 끝난 변환 46건 중 심볼을 지정한 건을 골라 심볼을 직접 넣은 변환과 비교한다. 확인할 때까지 심볼로 해석된 값은 미확인으로 둔다.

**공개 코어 수정 (C7).** SDM 모듈을 쓰지 않는 환경을 위한 최소 수정이다.

1. 사용자가 심볼이나 manifest를 지정했는데 전달할 수 없는 변환 방식이면 변환 전에 `SDM_SYMBOL_UNSUPPORTED`로 멈춘다. 인자 이름을 추측하지 않는다. v1로 연결한 SDM 모듈도 여기에 포함되므로 v1에서는 심볼을 명령이 아니라 모듈 설정에 지정한다.
2. 지정한 파일이 없으면 변환 전에 멈춘다.
3. 상태 파일에 지정한 값과 실제 전달 여부를 따로 기록한다.
4. 재사용 조건에 심볼과 manifest의 해시를 넣는다. 이전 상태 파일에 이 값이 없고 심볼이 지정돼 있으면 다시 변환한다.
5. 심볼을 지정하지 않은 기존 사용법은 결과가 바뀌지 않아야 한다.

사내 `convert.py`의 심볼 인자 이름은 SDM 모듈 안에만 두며 공개 코어에 넣지 않는다.

## 7. 300초 초과와 재개: 실측 후 확정

r0003의 `RUNNING` 재개, 호출 12회, 누적 30분은 확정안에서 뺐다. 실측 전에는 시간 초과를 해당 채널의 `TOOL_TIMEOUT`으로 기록하고 다른 채널로 계속한다. 다시 할 때는 그 채널을 처음부터 실행한다.

**지금까지 확인한 것.** 끝난 SDM 변환 46건은 모두 17초 이내였다. 상태 파일의 시작과 끝을 초 단위로 뺀 값이며 심볼을 넣거나 두 번 변환한 시간은 아니다. 변환 단계의 300초 초과 가능성은 낮아 보이지만 추출 시간은 재지 않았다. 따라서 방식은 아직 확정하지 않으며, 추출이 짧으면 R1을 우선 검토한다.

**실측 항목**

| 구분 | 측정값 |
|---|---|
| 단계별 시간 | **SDM 추출(우선)**, crash report 해석, AXF 읽기와 심볼 해석, 산출물 해시, 심볼을 넣은 SDM 변환, 전체와 필터 두 번 변환 |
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
| P10 | 그룹 스킬이 없는 격리 환경 → crash 모듈 결과 동일. SDM 모듈은 `sdm2-parser`가 없다는 이유를 표시하고 중단 |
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
| P29 | split-set의 파일 누락, 순번 불명, 다른 묶음 혼입, 겹침, 다른 epoch → 규칙대로 표시하거나 중단, 잘못된 누락·반복 판정 0건 |
| P30 | 전체 TXT에는 있고 KFLT 결과에는 없는 CNF → 누락 판정 0건 |
| P31 | SDM 모듈을 기존 코어(v1)와 새 코어(v2)에 각각 연결 → 같은 입력에서 TXT 동일 |
| P32 | 코어만 갱신, 모듈만 갱신, 모듈만 되돌림 → 변환 유지, 다른 모듈 파일 변경 0건 |
| P33 | SDM 모듈 실패 또는 v1 종료 후 계약 불일치 → 다른 parser나 v1로 전환 0건, 기존 TXT 입력은 정상 |
| P34 | SDM 모듈 미등록 → 기존 변환과 출력 동일 |
| P35 | 걸러진 로그만 있음, 필터 여부 불명 → 분석 완료, 원인은 후보까지, 필요한 로그 요청 |
| P36 | split-set과 KFLT 동시 적용 → 두 상태를 따로 표시, KFLT 결과로 빠진 파일을 대신한 경우 0건 |
| P37 | 키워드나 옵션 변경 → 새 `job_key`. 외부 회신용 결과에 실제 키워드 0건 |
| P38 | `sdm2-parser` 갱신 → 이전 TXT 재사용 0건, 미검증 해시 표시, 필요한 인자가 없으면 중단 |
| P39 | 심볼 미지정 → 변환은 하되 `symbol.used: false` 표시, 심볼로 해석된 값의 원인 확정 0건 |
| P40 | 같은 SDM의 전체 변환과 필터 변환 → 필터 TXT의 모든 줄이 전체 TXT에 존재, 다르면 필터 TXT 제외 |

## 9. 진행 순서

| 단계 | 담당 | 완료 조건 | 상태 |
|---|---|---|---|
| D1 계약 검토 | 업무 GPT | r0008에서 바뀐 항목의 ACCEPT 또는 CHANGE, §10 답 | 다음 단계 |
| D2 v0.11.61 설치 | 사내 실행자 | 아래 절차로 문서 4개를 옮기고 설치 확인 | 다음 단계 |
| D3 실측 | 사내 실행자 | §7 측정값 | 미착수 |
| D4 계약 확정 | 설계 담당, 사용자 | D1과 D3 반영, R1~R3 중 하나 선택 | 대기 |
| 구현 1 | 공개 코어 담당 | C0, C7과 관련 시험. crash 계약과 별개로 진행 가능 | **보류** |
| 구현 2 | 사내 모듈 담당 | SDM 모듈 v1 임시 연결. S1~S6, 심볼 전달. 코어 변경 없이 가능 | **보류** |
| 구현 3 | 공개 코어 담당 | C8과 SDM 관련 시험 | **보류** |
| 구현 4 | 사내 모듈 담당 | SDM 모듈 v2, split-set과 KFLT, v1과 비교, v1 종료 | **보류** |
| 구현 5 | 공개 코어 담당 | C1~C6과 나머지 §8 시험 | **보류** |
| 구현 6 | 사내 모듈 담당 | crash 모듈. I1~I5, 계약 시험 | **보류** |
| 통합 | 업무 GPT | 원인이 확인된 과거 crash로 비교. 시나리오 원인 3건 이상, 그 외 1건 이상 | **보류** |

SDM 모듈을 v2까지 마친 뒤 crash 모듈을 붙인다. v2 구현이 바로 가능하면 구현 2의 v1 연결은 생략해도 된다. 되돌릴 때는 해당 모듈의 등록만 해제하거나 이전 버전으로 바꾼다. 되돌린 뒤에는 기존 TXT를 재사용하지 않고 다시 변환한다.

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

| ID | 상태 | 남은 확인 | 확인 전 처리 |
|---|---|---|---|
| U1 | 단서 | QB가 빌드 식별자가 맞는지, 형식, AXF 안에서 읽는 방법 | 빌드 식별자로 보고, 읽지 못하면 `UNKNOWN` |
| U2 | 확인 | 버전 확인 방법 없음. 해시에 넣을 부속 파일 범위만 남음 | 범위를 모르면 digest `null`, 재사용 안 함 |
| U3 | **모름** | crash report 형식과 QB, CP Time, 실패 조건, cell 포함 여부 | 없는 값은 `null` |
| U4 | 단서 | 심볼 없이 변환할 때 기본 심볼을 쓰는지, manifest 필요 여부 | 심볼 사용 여부 미확인 |
| U5 | **모름** | split-set의 식별자, 순번, 예상 파일 수가 기록되는 위치 | split-set `UNKNOWN`, 이어 붙이지 않음 |
| U6 | 단서 | 문서와 코드의 단위가 일치하는지. epoch와 되돌아가는 비트 수 | `UNKNOWN`, 결합하지 않음 |
| U7 | 일부 확인 | `convert.py`의 필터 옵션이 KFLT인지, 옵션 없이 실행하면 전체가 나오는지, 추출 전에 이미 걸러지는 경우가 있는지 | `content.status`는 `UNKNOWN`, 누락 판정 안 함 |
| U8 | 단서 | 결과에 영향을 주는 설정의 전체 목록 | digest `null`, 재사용 안 함 |
| U9 | 일부 확인 | 추출 시간. 변환은 46건 최대 17초 | §7 실측 |
| U10 | **해결** | 없음. 필요한 코드는 crash 모듈 안으로 복사 가능(사용자 확인) | §3.1 I3 적용 |
| U11 | **해결** | 없음. 자료가 없으며 필수 입력도 아님(사용자 확인) | §6.1 적용. 진행을 막지 않음 |
| U12 | **모름** | 유실된 기록과 로그 종류를 추출 도구가 알려 주는지 | coverage `UNKNOWN` |

"모름"은 Job이 관련 문구를 찾지 못했다는 뜻이며 기능이나 자료가 없다는 뜻이 아니다. 단서의 파일과 줄 번호는 사내 Job 폴더의 `output/crash_question/v0461/EVIDENCE_local_only.txt`에 있으며 외부로 보내지 않는다.

이전 검토에서 이미 확인한 항목은 다시 조사하지 않고 결과만 적는다.

## 11. 업무 GPT 전달용 프롬프트

> 이 인계서 r0008에 따라 Issue Analyzer 전용 사내 독립 모듈 두 개의 설계를 검토해줘. SDM 모듈과 crash 모듈이며 둘 다 업무 GPT가 관리해. 구현과 등록은 하지 마. 이미 확인된 것은 다시 조사하지 말고 §10에 남은 확인만 읽기 전용으로 해줘. 순서는 이렇게 해. 첫째, EVIDENCE_local_only.txt의 위치를 읽고 단서인 U1, U4, U6, U8이 맞는지 판정해. 둘째, convert.py의 필터 옵션이 KFLT인지, 옵션 없이 실행하면 전체 로그가 나오는지 코드로 확인해. 셋째, crash report 예시와 추출 도구에서 U3, U5, U12를 확인해. 넷째, 이미 있는 기록에서 SDM 추출 시간을 찾아. 없으면 NOT_RUN으로 적고 새로 실행하지 마. 다섯째, §3.1 S4와 S5, §4.6의 심볼 없음과 두 번 변환, §5.3 split-set과 KFLT에 ACCEPT 또는 CHANGE로 답해. sdm2-parser는 고치거나 복사하지 않고, crash 모듈은 필요한 그룹 스킬 코드를 모듈 안으로 복사해 써도 되지만 실행 의존성은 두지 않아. 정상 로그, 절차 문서, 1분 이전 로그는 없으며 필수도 아니니 요청하거나 BLOCKER로 적지 마. v0.11.61 설치는 §9 절차를 실행자에게 전달하고, 사내 설치 승인을 확인한 뒤 진행하게 해. 확인하지 못하면 UNKNOWN으로 남겨. 사내 코드, crash report 원문, 로그, 실제 키워드와 QB, 내부 경로와 도구 이름은 외부로 보내지 마. 결과는 아래 양식으로 50줄 이내로 회신해.

- WORK/REV, 설치 버전, 문서 4개 이동 여부, `--check-only` 결과, v0.11.61 설치 결과
- U1~U9, U12: 답 / UNKNOWN / 확인 방법
- `convert.py`: 심볼이 없을 때 기본 심볼을 쓰는지, 필터 옵션이 KFLT인지, 옵션 없이 전체가 나오는지. 인자 이름은 적지 않음
- SDM 모듈: S1~S6 충족 여부, `ia-sdm/2` ACCEPT 또는 CHANGE와 이유, v1 임시 연결이 필요한지와 종료 조건
- 계약: digest, CP Time 근거, split-set, KFLT별 ACCEPT 또는 CHANGE와 이유
- crash 모듈 I1~I5: 충족 가능 여부와 실행 의존성이 남는 부분
- §7 실측: 사례 수, 단계별 최소·중앙·최대 시간과 크기. 없으면 NOT_RUN
- 코어 변경안 C0~C8에 대한 의견과 구현 순서
- BLOCKER 한 줄, NEXT_ACTION 한 가지와 담당

## 12. 확인 범위

공개 v0.11.60과 v0.11.61을 Linux에서 합성 입력으로 확인했다. 확인한 것은 §3.3의 갱신 시 provider 보존, §6.3 표의 동작, §4.6의 v1 동작과 한계, §6.4의 심볼 전달 결함, §9의 문서 4개 이동과 설치 절차다. CP Time 처리는 코드로 확인했다. 설계한 계약과 변경안은 구현하거나 시험하지 않았다. 사내에서는 읽기 전용 Job 결과만 받았고 `sdm2-parser`를 실행해 확인한 것은 없다. 실제 KFLT와 split-set 자료, 심볼 유무에 따른 변환 차이, 실제 crash report, AXF, trace, Windows 동작, skill-updater를 통한 갱신, 독립 리뷰는 NOT_RUN이다. 이 문서의 게시는 구현 승인이나 사내 실행을 뜻하지 않는다.
