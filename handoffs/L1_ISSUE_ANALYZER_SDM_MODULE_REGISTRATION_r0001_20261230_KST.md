# Issue Analyzer 사내 SDM 모듈 등록 안내 (0.11.63)

r0001 · 2026-12-30 KST · ISSUE-ANALYZER-20261114-001
대상: 업무 GPT, 사내 SDM 모듈 담당

사내 SDM 모듈 v2(`ia-sdm/2`)를 Issue Analyzer 0.11.63에 등록하고 확인하는 순서다. 계약 자체는 [모듈 계약 D4](L1_ISSUE_ANALYZER_SDM_CRASH_MODULE_CONTRACT_D4_r0001_20261230_KST.md)를 그대로 따른다. 이 문서는 등록 방법과 D4에서 형식을 정하지 않았던 부분만 담는다.

## 1. 등록 전 확인할 두 가지

D4에 자리나 세는 방법을 적지 않은 항목이다. 아래 중 하나면 그대로 등록할 수 있다.

| 항목 | 받는 형식 |
|---|---|
| `describe` 응답 | `version`, `tool_digest`, `config_digest`는 payload 바로 아래 또는 `producer` 안. 지원 계약 `ia-sdm/2`는 `schema`, `contract`, `contracts`, `supported_contracts` 중 하나. `expansion_ratio`와 `external_temp`는 payload 바로 아래 |
| 머리말이 있을 때 `artifacts[].lines` | 머리말을 뺀 번호와 포함한 번호 모두 가능. 모든 파트가 같은 방식이어야 함 |

줄 중간에서 나뉜 줄은 D4대로 앞 파트에 속한다. 뒤 파트의 줄 수에서 그 줄을 뺀다.

## 2. 순서

1. 시험용 홈에서 0.11.63 설치와 등록을 먼저 확인한다. 운영 설치와 등록은 사내 절차에 따라 승인받은 뒤 한다.
2. 현재 `providers.json`을 백업한다.
3. `adapter_catalog.json`에 승인된 후보로 추가한다. 위치는 `IA_PROVIDER_HOME`, 지정하지 않았으면 사용자 홈의 `.issue-analyzer/providers/`다.

```json
{
  "protocol": "ia-provider/1",
  "candidates": [
    {
      "name": "<모듈 이름>", "capability": "sdm", "approved": true,
      "entry": "<진입 파일.py>", "version": "<모듈 버전>", "sha256": "<진입 파일의 소문자 SHA-256>",
      "contract": "ia-sdm/2", "timeout": 600,
      "limits": {"max_text_bytes": 8589934592, "min_free_bytes": 10737418240}
    }
  ]
}
```

`timeout`은 1~1,800초다. `limits`는 생략할 수 있고 위 값이 기본값이다. 이미 다른 후보가 있으면 `candidates`에 항목만 더한다.

4. 등록하고 확인한다.

```text
skillsilent run issue-analyzer adapter-set -- --capability sdm --name <모듈 이름> --json
skillsilent run issue-analyzer adapter-test -- --capability sdm --json
```

`details.sdm.scope`가 `DESCRIBE_ONLY`면 연결만 확인한 것이다. 변환까지 확인하려면 승인된 비민감 표본을 `sdm_probe.sdm`(최대 8 MiB)으로 두고 `sdm_probe.json`에 `{"approved": true, "provider_sha256": "<진입 파일 해시>", "sha256": "<표본 해시>"}`를 적는다. 그러면 `CONVERT_COMPLETE` 또는 `CONVERT_PARTIAL`이 나온다.

5. 실제 SDM 하나로 평소처럼 분석한다. TXT가 나뉘는 SDM을 고른다.

## 3. 결과 읽기

| 표시 | 뜻과 할 일 |
|---|---|
| `SDM_TEXT_SET=parts N, ...` | 나뉜 TXT N개를 순서대로 읽음. `status`, `coverage`, `limits`를 함께 확인 |
| `PARSER_CONTRACT_MISMATCH` | 응답이나 등록이 계약과 다름. 괄호 안에 문제가 된 필드가 나옴 |
| `SDM_CONVERSION_TIMEOUT` | 한도를 넘음. `--conversion-timeout`을 1,800초까지 늘려 처음부터 다시 실행 |
| `SDM_DISK_LOW` | 남은 공간 부족. 필요한 크기와 남은 크기가 표시됨. 공간을 확보하거나 담당자가 `limits`를 조정 |
| `SDM_CONVERSION_RUNNING` | 이전 변환이 아직 실행 중. 끝난 뒤 다시 실행 |
| `SDM module reported <코드>` | 모듈이 돌려준 오류 코드 |

- 완주를 확인하지 못하면 `PARTIAL`로 분석을 계속한다. 이때 "로그에 없다"는 사실에 근거한 원인은 B까지만 나온다.
- 등록한 뒤에는 `sdm_parser.json`에 저장된 변환기, 심볼, manifest를 쓰지 않는다. 필요한 값이 모듈 설정에 있는지 확인한다. 실행할 때 직접 지정한 심볼은 모듈에 전달한다.
- `skillsilent`나 예약 실행의 제한 시간은 변환 한도보다 길어야 한다. 검증 시간도 더해진다.
- 모듈을 고치면 진입 파일 해시가 달라지므로 후보 목록을 고치고 `adapter-set`을 다시 한다.

## 4. 되돌리기

백업한 `providers.json`으로 되돌린다. 이전 v2 변환 결과는 다시 쓰지 않으며, 코어와 모듈 파일은 지우지 않아도 된다.

## 5. 업무 GPT 전달용 프롬프트

> Issue Analyzer 0.11.63이 ia-sdm/2 모듈을 지원해. 이 문서를 보고 시험용 홈에서 먼저 확인해줘. 먼저 우리 모듈의 describe 응답과 머리말 줄 번호가 §1에 맞는지 코드로 확인해. 맞지 않으면 모듈을 고치지 말고 다른 점만 알려줘. 맞으면 §2대로 등록하고, 나뉜 TXT가 나오는 SDM 1건과 나뉘지 않는 SDM 1건을 분석해. 운영 등록은 내가 확인한 다음에 해. 사내 코드, 로그 원문, 경로, 키워드, QB는 외부로 보내지 마. 결과는 아래 양식으로 20줄 이내로 알려줘.

- §1의 두 항목: 맞음 / 다름과 이유
- `adapter-test`: PASS / FAIL, `scope`, 실패하면 `step`, `code`, `detail`
- SDM 2건: 상태, 파트 수, `status`, `coverage`, `limits`, 변환 시간, 분석 완료 여부
- 오류가 있으면 표시된 코드와 필드 이름
- 다음에 필요한 결정 한 가지

## 6. 확인 범위

공개 0.11.63을 Linux에서 모의 모듈로 시험했다. 실제 사내 모듈, 사내 SDM, `skillsilent`를 통한 실행, Windows, 독립 리뷰는 NOT_RUN이다. 이 문서의 게시는 사내 설치나 운영 등록 승인을 뜻하지 않는다.
