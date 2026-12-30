# Issue Analyzer 사내 SDM·crash 모듈 계약 (D4)

r0001 · 2026-12-30 KST · ISSUE-ANALYZER-20261114-001
대상: 업무 GPT, 사내 모듈 담당 · **계약 확정안, 구현 보류**

사내에서 만들 두 모듈의 계약과 할 일만 담았다. 이 문서만으로 진행할 수 있다. 공개 Issue Analyzer 코어를 어떻게 고칠지는 [별도 개발안](L1_ISSUE_ANALYZER_CORE_C0_C7_C8_DEVELOPMENT_PLAN_r0001_20261230_KST.md)에 있으며 업무 GPT가 볼 필요는 없다. [이전 설계 r0008](L1_ISSUE_ANALYZER_CRASH_MODULE_DESIGN_HANDOFF_r0008_20261230_KST.md)과 다르면 이 문서를 따른다.

이 문서는 공개 저장소에서 작성했다. 사내 코드, 로그 원문, 실제 키워드, QB, 내부 경로는 들어 있지 않다. 사내 실측은 수치 대신 필요한 한도와 규칙으로만 반영했다. 전달 과정에서 차단되면 내용을 바꿔 다시 보내지 말고 사내 보안 검토나 예외 절차로 확인한다.

**D4에서 정한 것**

| 항목 | 결정 |
|---|---|
| SDM 계약 버전 | `ia-sdm/2`만 만든다. v1 임시 연결은 생략한다 |
| 나뉜 TXT | 합치지 않고 순서가 있는 묶음으로 돌려준다(§2.3) |
| 종료 코드 1 | 나뉜 TXT와 함께 나오면 완주한 결과일 수 있다. 종료 코드가 아니라 실행별 완주 확인으로 판정한다(§3) |
| 대용량 | 전체를 메모리에 올리지 않고 순차로 처리한다(§4) |
| 디스크 | 시작 전 확인, 실행 중 감시, 실패한 시도만 정리(§4) |
| 시간 제한 | 변환 한 번에 기본 600초, 최대 1,800초. 중간 재개는 만들지 않는다(§5) |
| 필터 TXT | 전체 변환과 별도 호출로 분리하고 기본은 만들지 않는다(§2.4) |

## 1. 두 모듈의 역할

- **SDM 모듈:** `sdm2-parser`를 호출하는 연동부다. 심볼과 설정을 전달하고 결과를 확인한다. parser를 고치거나 복사하지 않는다.
- **crash 모듈:** crash report를 해석하고 last min trace를 SDM으로 꺼낸다. SDM을 TXT로 바꾸지 않는다.
- 두 모듈은 서로를 호출하거나 파일을 공유하지 않는다. 코어가 차례로 부르고, 로그 분석과 원인 판정도 코어가 한다.
- **SDM 모듈을 먼저 만든다.** crash 모듈은 SDM 모듈 시험을 마친 뒤 붙인다.

### 1.1 그룹 스킬 의존성 범위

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

### 1.2 위치와 구성

- provider는 코어 밖의 `IA_PROVIDER_HOME`에 둔다. 기본 위치는 사용자 홈의 `.issue-analyzer/providers/`다. 코어의 `scripts/`나 다른 폴더에는 파일을 추가하지 않는다.
- 진입 파일은 하나이고 나머지 모듈은 전용 하위 폴더에 둔다. `python -I`로 실행되면 옆 파일을 자동으로 import할 수 없으므로 진입 파일이 자기 폴더를 명시해 불러온다.
- 코어는 진입 파일의 해시만 확인한다. provider는 전체 파일의 해시 목록을 갖고, 진입 파일에 그 목록의 해시를 넣는다. 실행할 때마다 목록을 확인하고 다르면 해석하지 않고 종료한다. 이렇게 하면 진입 파일 해시 하나로 전체를 고정할 수 있다.
- crash 모듈과 SDM 모듈은 폴더, 진입 파일, 설정, 해시 목록, 버전을 각각 둔다. 한쪽을 바꾸거나 되돌려도 다른 쪽에 영향이 없어야 한다. 같은 기능이 필요하면 각자 구현한다.
- 두 모듈의 버전, 백업, 배포는 코어와 따로 관리한다.
- 코어의 `data/config/sdm_parser.json`은 SDM 모듈을 등록하지 않은 사용자를 위해 남긴다. 등록한 환경에서는 `sdm2-parser` 호출 설정을 SDM 모듈에서만 관리해 두 설정이 어긋나지 않게 한다.

### 1.3 등록과 버전

- 등록 정보에 `contract: "ia-sdm/2"`를 적는다. 현재 공개 버전 v0.11.61은 이 필드를 모르고 옛 방식으로 부르므로, **모듈은 옛 방식의 호출을 받으면 변환하지 않고 0이 아닌 코드로 끝낸다.** v2를 지원하는 코어가 나오기 전에는 운영에 등록하지 않는다.
- 선택 필드 추가는 같은 계약 버전에서 허용한다. 모르는 필드는 무시하고 기록한다. 필수 필드나 의미가 바뀌면 계약 버전을 올린다.
- 모듈이 실패해도 다른 parser나 v1로 바꾸지 않는다. 이미 만든 TXT를 입력하는 기존 방법은 계속 쓸 수 있다.

## 2. SDM 모듈 계약 `ia-sdm/2`

### 2.1 호출

- `python -I <진입 파일> ia-provider/1 sdm`으로 실행하고 stdin과 stdout으로 JSON을 한 건씩 주고받는다. 응답 JSON은 1 MiB까지이며 로그는 파일로 전달한다. 봉투의 `request_sha256`은 받은 원문 바이트의 해시다.
- `op`는 `describe`와 `convert`다. `describe`는 업무 파일을 읽지 않고 30초 안에 모듈 버전, 지원 계약, `tool_digest`, `config_digest`, `expansion_ratio`를 돌려준다. `expansion_ratio`는 이 parser에서 실측한 입력 대비 TXT 크기의 최댓값이며 모르면 `null`이다.
- `convert` 한 번은 parser를 한 번만 실행한다. 해석 실패는 종료 코드 0과 `status: "FAILED"`로 알린다. 모듈 자신의 종료 코드와 parser의 종료 코드를 구분한다.
- `job_key`는 계약 버전, 모든 trace와 심볼과 manifest의 해시, split-set 정보, `requested`, 모듈 버전과 진입 파일 해시, 두 digest로 계산한다. `limits`와 경로는 넣지 않는다. 하나라도 바뀌면 이전 결과를 쓰지 않는다.

### 2.2 요청과 응답

모두 가상 값이다. 확인할 수 없는 값은 빈 문자열이나 0이 아니라 `null` 또는 `UNKNOWN`으로 쓴다.

```json
{
  "schema": "ia-sdm/2",
  "op": "convert",
  "job_key": "<코어가 계산한 SHA-256>",
  "tool_digest": "<describe가 돌려준 값>",
  "config_digest": "<describe가 돌려준 값>",
  "exchange_dir": "<이번 시도 전용 폴더의 절대 경로>",
  "inputs": {
    "traces": [
      {"id": "A1", "sequence_hint": null, "path": "<절대 경로>", "size_bytes": 5000000, "sha256": "<해시>"}
    ],
    "split_set": null,
    "source_filter": "UNKNOWN",
    "symbol": {"path": "<절대 경로>", "size_bytes": 100000, "sha256": "<해시>"},
    "manifest": null
  },
  "requested": {
    "variant": "FULL",
    "start": null,
    "end": null,
    "log_sources": []
  },
  "expected": {"branch": "<branch>", "qb": null},
  "limits": {"timeout_seconds": 600, "max_text_bytes": 8589934592, "min_free_bytes": 10737418240}
}
```

아래는 종료 코드 1과 함께 TXT가 둘로 나뉘었고, 이번 실행의 완주는 확인하지 못한 경우의 응답이다. 완주를 확인하면 `status`는 `COMPLETE`, `complete`는 `VERIFIED`가 된다.

```json
{
  "schema": "ia-sdm/2",
  "job_key": "<요청과 같은 값>",
  "producer": {"name": "example-sdm-module", "version": "1.0", "tool_digest": "<해시>", "config_digest": "<해시>"},
  "variant": "FULL",
  "status": "PARTIAL",
  "missing": ["COMPLETION_CHECK"],
  "error": null,
  "process": {"exit_code": 1, "outcome": "SPLIT_OUTPUT", "basis": "OBSERVED_RUNS", "completion_check": "NONE"},
  "parser": {"role": "sdm2-parser", "version": null, "sha256": "<해시>", "parser_verified": false},
  "symbol": {"requested": true, "used": true, "origin": "REQUEST", "sha256": "<심볼 해시>", "qb": null, "match": "UNKNOWN", "method": "NONE"},
  "manifest": {"requested": false, "used": false, "origin": null, "sha256": null},
  "clock": {
    "domain": "CP",
    "unit": "UNKNOWN",
    "ticks_per_second": null,
    "epoch": {"kind": "UNKNOWN", "id": null},
    "wrap_bits": null,
    "basis": {
      "unit": {"source": "NONE", "ref": null, "evidence": null},
      "epoch": {"source": "NONE", "ref": null, "evidence": null},
      "wrap_bits": {"source": "NONE", "ref": null, "evidence": null}
    }
  },
  "text_set": {"parts_expected": null, "parts_present": 2, "order_source": "PARSER_RULE", "complete": "UNVERIFIED", "total_bytes": 900000, "total_lines": 9300},
  "coverage": {
    "status": "UNKNOWN",
    "requested": {"start": null, "end": null},
    "actual": {"start": "30500", "end": "90000"},
    "ends_at_crash": null,
    "gaps": null,
    "dropped_records": null,
    "log_sources": {
      "included": [],
      "excluded": [],
      "status": "UNKNOWN"
    },
    "split_set": {
      "status": "UNKNOWN",
      "id": null,
      "expected": null,
      "present": 1,
      "order_verified": false,
      "members": []
    },
    "content": {"status": "UNKNOWN", "source_filter": "UNKNOWN", "convert_filter": "NONE"}
  },
  "artifacts": [
    {
      "id": "T1",
      "kind": "LOG_TEXT",
      "format": "TXT",
      "encoding": "utf-8",
      "path": "artifacts/full_0001.txt",
      "part": 1,
      "header_lines": 0,
      "lines": {"start": 1, "end": 5000},
      "start": "30500",
      "end": "60000",
      "size_bytes": 500000,
      "sha256": "<파일 해시>"
    },
    {
      "id": "T2",
      "kind": "LOG_TEXT",
      "format": "TXT",
      "encoding": "utf-8",
      "path": "artifacts/full_0002.txt",
      "part": 2,
      "header_lines": 0,
      "lines": {"start": 5001, "end": 9300},
      "start": "60000",
      "end": "90000",
      "size_bytes": 400000,
      "sha256": "<파일 해시>"
    }
  ]
}
```

- **심볼:** 사용자가 지정한 심볼이 모듈 설정보다 우선한다. `used: true`는 parser에 실제로 전달했을 때만 쓴다. 쓸 수 없으면 `SYMBOL_UNSUPPORTED`나 `SYMBOL_NOT_FOUND`로 실패한다. 지정하지 않았으면 변환은 하되 `used: false`, `match: "UNKNOWN"`으로 적고 `missing`에 `SYMBOL`을 넣는다.
- **심볼 불일치:** QB가 다르면 `BUILD_MISMATCH`로 실패한다. QB를 읽지 못하면 변환은 하되 `match: "UNKNOWN"`이다. 기준은 §6.1과 같다.
- **오류 코드:** §7.4의 공통 코드에 `SYMBOL_UNSUPPORTED`, `SYMBOL_NOT_FOUND`, `BUILD_MISMATCH`, `PARSER_INCOMPATIBLE`, `SPLIT_SET_INVALID`, `DISK_LOW`, `OUTPUT_TOO_LARGE`를 더한다. 추가한 코드는 자동으로 재시도하지 않는다.

### 2.3 나뉜 TXT 묶음 `text_set`

이름이 비슷한 세 가지를 섞지 않는다.

| 구분 | 의미 | 필드 |
|---|---|---|
| split-set | **입력** trace가 여러 SDM 파일로 나뉨 | `coverage.split_set` |
| 나뉜 TXT | 변환 **출력**이 커서 여러 TXT로 나뉨 | `text_set`, `artifacts[].part` |
| KFLT | 키워드로 일부 로그만 남김 | `coverage.content`, `variant` |

- 모듈은 나뉜 TXT를 **합치지 않는다.** 합치면 디스크를 두 배로 쓰고 읽기도 한 번 늘어난다. 코어가 순서대로 이어 읽는다.
- `part`는 1부터 빠짐없이 매긴다. `lines`는 묶음 전체에서 이어지는 줄 번호다. 인용에는 산출물 `id`와 그 파일 안의 줄 번호를 함께 쓴다.
- 순서의 근거는 `order_source`에 적는다. `PARSER_RULE`은 parser 코드에서 확인한 출력 이름 규칙, `HEADER`는 파일에 적힌 순번, `UNKNOWN`은 근거 없음이다. 이름만 보고 짐작한 순서는 `UNKNOWN`이다. 숫자는 문자열 순서가 아니라 값으로 정렬한다(`_10`이 `_2` 뒤).
- 순서가 `UNKNOWN`이거나 이웃한 파일의 CP Time이 설명 없이 되돌아가면 하나의 로그로 묶지 않고 `FAILED`로 돌려준다. 되돌아감을 판단할 때는 §6.2를 따른다.
- 줄 중간에서 파일이 나뉘면 앞 파일의 마지막 줄과 뒤 파일의 첫 줄을 한 줄로 이어 읽는다. 이 줄의 번호는 앞 파일에 속한다.
- 파일마다 같은 머리말이 반복되면 `header_lines`에 줄 수를 적는다. 코어는 이 줄을 분석에서 뺀다.
- 이번 실행에서 만든 파일만 묶는다. 빈 전용 폴더에서 시작해 이전 시도의 파일이 섞이지 않게 한다. 예상하지 못한 파일이 있으면 무시하지 않고 `missing`에 `UNEXPECTED_OUTPUT`을 적는다.
- parser가 기본 이름의 TXT 하나와 추가 파일을 함께 만들어도 하나만 돌려주지 않는다.
- `complete`는 `VERIFIED`, `UNVERIFIED`, `INCOMPLETE` 중 하나이며 판정은 §3을 따른다.

### 2.4 전체 변환과 필터 변환

- `requested.variant`는 `FULL` 또는 `FILTERED`다. 한 번에 하나만 만든다. 필터 변환이 실패하거나 시간을 넘겨도 전체 변환 결과는 남는다.
- 기본은 `FULL`만 만든다. `FILTERED`는 요청할 때만 만들고 산출물 `kind`를 `LOG_TEXT_FILTERED`로 적는다. 요청과 응답에 원본 전체 변환의 `job_key`를 `derived_from`으로 넣고, 필터 조건은 해시와 개수만 적는다.
- 전체 변환은 필터 옵션 없이 실행한다. 옵션이 없어도 기본 필터가 걸리면 `convert_filter`를 `KEYWORD`로 적는다.
- 필터 TXT의 모든 로그 줄은 같은 순서로 전체 TXT에 있어야 한다. 두 묶음을 나란히 읽으며 확인하고, 다르면 필터 TXT만 버린다.

## 3. parser 종료 코드 판정

사내 실측에서 **종료 코드 1과 나뉜 TXT가 함께 나온 변환은 끝까지 완료됐다**(사용자 확인). 그래서 종료 코드 1만으로 실패로 처리하지 않는다. 다만 실제 실패에서도 1이 나오는지는 모르므로, 종료 코드만으로 성공이라고도 하지 않는다. **실행할 때마다 끝까지 변환됐는지를 따로 확인한다.**

| 종료 코드와 출력 | 끝까지 변환됐는지 확인 | `outcome` | `status` |
|---|---|---|---|
| 0, TXT 있음 | 확인됨 | `OK` | `COMPLETE` |
| 1, 나뉜 TXT | 확인됨 | `SPLIT_OUTPUT` | `COMPLETE` |
| 0 또는 1, TXT 있음 | 확인할 방법이 없음 | `OK` 또는 `SPLIT_OUTPUT` | `PARTIAL`, `complete: "UNVERIFIED"`, `missing`에 `COMPLETION_CHECK` |
| 0 또는 1, TXT 있음 | 도중에 끊긴 흔적이 있음 | `ERROR` | `PARTIAL`, `complete: "INCOMPLETE"` |
| 1, 나뉘지 않은 TXT 하나 | 실측에서 확인한 경우가 아님 | `UNKNOWN` | `PARTIAL`, `missing`에 `PARSER_EXIT_MEANING` |
| 0 또는 1, TXT 없음 | | `ERROR` | `FAILED`, `TOOL_FAILED` |
| 그 밖의 코드 | | `UNKNOWN` | `FAILED`, `TOOL_FAILED` |
| 시간 초과, 강제 종료, 디스크 부족 | | `ERROR` | `FAILED`. 남은 TXT를 쓰지 않음 |

`complete`가 `VERIFIED`가 아니면 **있는 로그는 근거로 쓰고, 없는 로그는 근거로 쓰지 않는다.** 이때 `coverage.status`는 `FULL`이 될 수 없고, 누락을 근거로 한 원인은 후보까지만 제시한다. 반대로 `VERIFIED`여도 원본 trace에 유실이 있으면 `coverage`는 `PARTIAL`이다.

**완주 확인 방법.** 아래 중 하나 이상을 실행마다 확인하고 `process.completion_check`에 적는다.

| 값 | 확인 내용 |
|---|---|
| `RECORD_COUNT` | SDM의 기록 수와 parser가 처리한 기록 수가 같음 |
| `END_TIME` | SDM의 마지막 시각과 마지막 TXT의 마지막 CP Time이 같음 |
| `PARSER_SUMMARY` | parser가 완료 시에만 남기는 문구나 요약이 있음. 실패할 때는 나오지 않는 것을 코드로 확인해야 함 |
| `NONE` | 확인할 방법이 없음 |

TXT가 크다는 사실, 종료 코드, 파일이 여러 개라는 사실은 완주의 근거가 아니다. 순서와 경계도 §2.3을 따라 이상이 없어야 `VERIFIED`다.

**사내에서 정할 것**

| ID | 확인할 것 | 쓰임 |
|---|---|---|
| X1 | 이번 실측에서 완주를 무엇으로 확인했는지 | 위 표의 방법 중 하나로 자동화 |
| X2 | parser 코드에서 1을 돌려주는 모든 위치와 조건 | 분할 외에도 1이 나오는지 확인 |
| X3 | 시험용 복사본에서 손상되거나 중간에 잘린 SDM을 넣었을 때의 종료 코드와 완주 확인 결과 | 실패를 완주로 잘못 판단하지 않는지 확인 |

종료 코드의 의미를 코드로 확인했으면 `basis: "CODE"`, 실측으로만 확인했으면 `basis: "OBSERVED_RUNS"`로 적는다. parser 해시가 바뀌면 `basis: "NONE"`으로 되돌리고 X2와 X3을 다시 확인한다. 이때도 완주가 확인되면 결과는 쓸 수 있으나 `parser_verified: false`로 표시한다.

## 4. 대용량과 디스크

**순차 처리**

- 모듈은 TXT와 SDM 전체를 메모리에 올리지 않는다. 연동부 자체의 메모리 사용은 512 MiB 이내로 한다. parser의 사용량은 따로 기록한다.
- 해시, 줄 수, 처음과 마지막 CP Time, 인코딩 확인은 파일을 **한 번 읽는 동안** 함께 한다.
- parser의 stdout과 stderr는 파일로 받고 끝부분 64 KiB만 확인한다. 응답에 로그 내용을 넣지 않는다.

**디스크**

| 시점 | 담당 | 처리 |
|---|---|---|
| 시작 전 | 코어 | `SDM 크기 × expansion_ratio × 1.2 + min_free_bytes`보다 남은 공간이 적으면 시작하지 않고 `DISK_LOW`. 비율을 모르면 `min_free_bytes`만 확인 |
| 실행 중 | 코어 | 5초마다 남은 공간과 출력 크기를 확인. `min_free_bytes`의 절반 미만이면 `DISK_LOW`, `max_text_bytes` 초과면 `OUTPUT_TOO_LARGE`로 하위 프로세스까지 종료 |
| 실패 후 | 코어 | 이번 시도 폴더만 지움. 입력, 다른 작업, 이전 성공 결과는 건드리지 않음 |
| 성공 후 | 코어 | 같은 `job_key`의 결과는 하나만 보관. 오래된 변환 결과는 목록과 크기만 보여 주고 자동으로 지우지 않음 |

- 기본 한도는 `max_text_bytes` 8 GiB, `min_free_bytes` 10 GiB다. 운영 설정으로 바꾼다. 8 GiB는 TXT 묶음의 합계 기준이다.
- 모듈은 parser의 임시 파일도 `exchange_dir` 안에 만들게 한다. 그렇게 할 수 없으면 위치와 정리 여부를 `describe`의 `external_temp`에 표시한다. 다른 드라이브의 공간은 코어가 확인하지 못한다.
- 모듈은 파일을 지우지 않는다. 심볼릭 링크와 폴더 밖 출력은 거절된다.

## 5. 시간 제한

300초는 실제 최대 변환 시간에 여유 50%를 더하면 모자란다. 변환 시간이 수 분 이내이므로 중간 재개 대신 한도를 늘린다.

| 작업 | 기본 | 최대 | 비고 |
|---|---|---|---|
| `describe` | 30초 | 30초 | |
| SDM `convert` 한 번 | 600초 | 1,800초 | 전체와 필터를 따로 계산 |
| crash report 해석 | 300초 | 600초 | |
| last min trace 추출 | 600초 | 1,800초 | **임시값.** 추출 시간을 재지 않았으므로 실측 후 정함 |

- 코어의 해시와 검증 시간은 여기에 넣지 않고 따로 기록한다.
- 시간을 넘기면 코어가 하위 프로세스까지 끝내고 `TOOL_TIMEOUT`으로 기록한다. 남은 TXT는 쓰지 않는다. 자동으로 다시 실행하지 않으며, 사용자가 한도를 늘려 처음부터 다시 실행할 수 있다.
- 출력이 한동안 늘지 않아도 멈춘 것으로 단정해 끝내지 않는다. 마지막으로 출력이 늘어난 시각만 기록한다.
- 코어를 부르는 쪽의 제한 시간은 이 값보다 길어야 한다. 바깥에서 먼저 끊기면 다음 실행이 남은 시도를 확인하고 정리한 뒤 처음부터 시작한다.
- 제한 시간을 바꿔도 `job_key`는 바뀌지 않는다.

## 6. 공통 판정 규칙

### 6.1 AXF/QB 검증

이 문서에서 AXF는 심볼을 담은 실행 이미지, QB는 빌드 식별자를 뜻한다. QB의 정확한 의미와 형식은 사내에서 확인한다(§9).

| `match` | 조건 | 처리 |
|---|---|---|
| `MATCH` | AXF 안의 식별자나 승인된 빌드 기록으로 확인한 QB가 crash report의 QB와 일치 | AXF로 얻은 심볼과 코드 위치 사용 |
| `MISMATCH` | 두 식별자를 모두 읽었고 서로 다름 | AXF로 얻은 심볼, 파일, 줄을 모두 버림. 주소는 보존하고 이유를 `AXF_MISMATCH`로 표시 |
| `UNKNOWN` | 한쪽이라도 읽지 못함 | 검색 힌트로만 사용. 코드 위치 확정과 원인 확정 금지 |

- `method`는 `EMBEDDED_ID`, `BUILD_RECORD`, `NAME_ONLY`, `NONE` 중 하나다. `BUILD_RECORD`는 승인된 빌드 기록에서 QB와 AXF 해시의 연결을 확인한 경우다. 파일명이나 폴더명만 같은 `NAME_ONLY`는 항상 `UNKNOWN`이다.
- crash report에 이미 심볼이 있으면 `symbol_source`를 `REPORT`로 쓴다. provider가 AXF로 해석하면 `AXF`로 쓴다. 두 결과가 다르면 report 값을 바꾸지 않고 차이를 `missing`에 남긴다.
- AXF가 없어도 crash report 해석은 가능해야 한다. 이때 `identity.axf`는 `null`이다.
- crash report, trace, 분석 대상 소스의 QB를 함께 비교한다. 다르면 결합하지 않고, 하나라도 모르면 원인을 확정하지 않는다.
- SDM 변환에 쓰는 심볼도 같은 기준으로 SDM 모듈이 확인한다(§2).

### 6.2 CP Time 단위와 epoch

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

### 6.3 Coverage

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
- 순서를 확인할 수 없거나 다른 묶음의 파일이 섞이면 하나의 로그로 묶지 않고 `SPLIT_SET_INVALID`로 실패한다. 빠진 파일이 있어도 나머지의 순서가 확인되면 `PARTIAL`로 돌려주고 경계를 표시한다.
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

### 6.4 확인할 수 없는 프레임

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

## 7. crash 모듈 계약 `ia-crash/1`

봉투, 응답 크기, 종료 코드, `job_key` 원칙은 §2.1과 같다. `python -I <진입 파일> ia-provider/1 crash`로 실행한다. `op`는 `describe`와 `run`이며 `run`은 채널 하나를 처리한다.

### 7.1 요청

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

### 7.2 응답: `crash_report`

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

### 7.3 응답: `last_min_trace`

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

### 7.4 채널 상태와 오류

| 상태 | 의미 |
|---|---|
| `COMPLETE` | 요청한 결과를 모두 얻음. 내용의 한계는 `coverage` 등에 따로 표시 |
| `PARTIAL` | 일부만 얻음. 빠진 항목을 `missing`에 적음 |
| `FAILED` | 얻지 못함. `error.code`와 `error.retryable` 필수 |
| `NOT_AVAILABLE` | 입력이 없거나 해당 자료가 원래 없음 |

- 오류 코드는 `INPUT_UNSUPPORTED`, `INPUT_CORRUPT`, `ACCESS_DENIED`, `INTEGRITY_FAILED`, `TOOL_FAILED`, `TOOL_TIMEOUT`, `INTERNAL`이다. 재시도할 수 있는 것은 뒤의 셋뿐이다.
- `RUNNING`은 쓰지 않는다. 중간 재개는 이번 계약에 없다(§5).
- crash report가 텍스트가 아니면 읽을 수 있는 사본을 `CRASH_REPORT_TEXT` 산출물로 함께 주고 `evidence.source`에 그 `id`를 쓴다.
- `type`은 `WDT`, `ASSERT`, `DATA_ABORT`, `NULL_POINTER`, `OOB`, `PANIC`, `HANG`, `UNKNOWN`으로 시작한다.

## 8. 모듈 시험

모두 NOT_RUN이다. 모의 parser로 먼저 시험하고, 사내 자료로는 M01, M02, M04, M08을 확인한다.

| ID | 입력 → 기대 결과 |
|---|---|
| M01 | 종료 코드 0, TXT 1개 → `text_set` 1개, 끝까지 변환된 것을 확인한 때만 `COMPLETE` |
| M02 | 종료 코드 1, 나뉜 TXT, 완주 확인됨 → `COMPLETE`, 모든 파일 포함 |
| M03 | 종료 코드 1, 나뉜 TXT, 완주 확인 불가 → `PARTIAL`. 마지막 구간이 빠진 경우는 `INCOMPLETE`. 손상된 SDM이 `COMPLETE`가 된 경우 0건 |
| M04 | TXT 12개 → `_10`이 `_2` 뒤에 오고 줄 번호가 이어짐 |
| M05 | 기본 이름 TXT와 추가 파일이 함께 있음 → 모두 포함 |
| M06 | 줄 중간 분할, 반복 머리말, 빈 파일 → 규칙대로 처리, 잃은 줄 0개 |
| M07 | 이전 시도의 파일이 남은 폴더 → 이번 결과에 섞인 파일 0개 |
| M08 | 수 GiB의 TXT → 연동부 메모리 512 MiB 이내 |
| M09 | 시간 초과, 디스크 부족, 크기 초과 → 하위 프로세스 0개, 부분 결과 사용 0건, 다른 작업 파일 변경 0건 |
| M10 | 심볼 지정, 미지정, 없는 파일, 지원하지 않음 → 실제 전달 여부가 응답과 같음 |
| M11 | 심볼, 설정, parser 변경 → digest 또는 `job_key` 변경. 제한 시간만 변경 → 같음 |
| M12 | 필터 변환 실패 → 전체 변환 결과 유지 |
| M13 | 옛 방식 호출 → 변환하지 않고 0이 아닌 코드 |
| M14 | 그룹 스킬이 없는 환경 → crash 모듈 결과 동일. SDM 모듈은 이유를 표시하고 중단 |
| M15 | 모듈 파일 변조 → 실행 거절 |
| M16 | crash report 일부만 해석, 추출 실패 → 다른 채널 결과 유지 |

## 9. 사내에서 확인할 것

| 순서 | 항목 | 모를 때의 처리 |
|---|---|---|
| 1 | 완주 확인 방법과 실패 시 종료 코드(X1~X3) | 완주를 확인하지 못한 결과는 `PARTIAL`로 사용 |
| 2 | 나뉜 TXT의 이름 규칙, 나뉘는 기준, 머리말 반복, 줄 중간 분할 여부 | 순서를 모르면 묶지 않음 |
| 3 | 가장 큰 TXT가 파일 하나의 크기인지 묶음의 합계인지 | 8 GiB 한도 유지 |
| 4 | 필터 옵션이 KFLT인지, 옵션 없이 전체가 나오는지 | `content.status`는 `UNKNOWN` |
| 5 | last min trace 추출 시간 | §5의 임시값 |
| 6 | 결과에 영향을 주는 parser의 설정과 부속 파일 | digest `null`, 재사용 안 함 |
| 7 | QB와 AXF에서 읽는 방법, CP Time의 단위와 epoch, split-set 순번의 위치, 유실 정보 | `UNKNOWN` |
| 8 | crash report의 형식과 들어 있는 항목 | 없는 값은 `null` |

## 10. 업무 GPT 전달용 프롬프트

> 이 문서는 Issue Analyzer와 연결할 사내 SDM 모듈과 crash 모듈의 계약이야. 구현과 등록은 아직 하지 마. SDM 모듈은 ia-sdm/2만 만들고 v1은 만들지 않아. sdm2-parser는 고치거나 복사하지 않고 호출만 해. 종료 코드 1과 나뉜 TXT가 나온 변환이 완주했다는 것은 이미 확인됐어. 먼저 §3의 X1~X3을 확인해서 실행할 때마다 완주를 자동으로 판정할 방법을 정해줘. 이미 한 변환 결과와 parser 코드를 쓰고, 손상된 입력 시험은 시험용 복사본에서만 해. 근거가 부족하면 UNKNOWN으로 남겨. 다음으로 §9의 2~8을 확인하고, §2~§5의 계약에 ACCEPT 또는 CHANGE로 답해줘. CHANGE는 이유와 대안을 한 줄씩 적어. 사내 코드, 로그 원문, crash report, 실제 키워드와 QB, 내부 경로는 외부로 보내지 마. 결과는 아래 양식으로 30줄 이내로 회신해.

- X1~X3: 답 / UNKNOWN / 근거 종류(코드, 비교, 문서)
- 완주 확인 방법: RECORD_COUNT / END_TIME / PARSER_SUMMARY / NONE. 실패할 때도 종료 코드 1이 나오는지: 예 / 아니오 / UNKNOWN
- §9의 2~8: 답 / UNKNOWN
- §2 묶음 계약, §3 종료 코드, §4 대용량과 디스크, §5 시간 제한: ACCEPT 또는 CHANGE와 이유
- 독립성 규칙 I1~I5, S1~S6: 충족 가능 여부
- BLOCKER 한 줄, NEXT_ACTION 한 가지와 담당

## 11. 확인 범위

계약은 설계이며 구현하거나 시험하지 않았다. 사내 변환 결과는 사용자가 알려 준 요약만 반영했다. 종료 코드 1과 나뉜 TXT의 완주도 사용자 확인이며 직접 시험하지 않았다. 실제 `sdm2-parser`, 실패 시 종료 코드, 자동 완주 확인, 추출 시간, crash report, Windows 동작, 독립 리뷰는 NOT_RUN이다. 이 문서의 게시는 구현이나 사내 등록 승인을 뜻하지 않는다.
