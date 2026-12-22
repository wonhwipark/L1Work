# Issue Analyzer v0.11.52 → v0.11.58 갱신 차단 진단 | 업무 GPT 인계서

r0003 · 공개 전달본 · 2026-12-23 KST · ISSUE-ANALYZER-20261114-001 · JOBLIST-NRTX-20261112-001

**현재 상태**  Job List v0.4.40 정식 Latest Release 게시 및 원격 다운로드 검증 PASS. 사내 설치와 현장 진단은 NOT_RUN이다. 기존 승인된 예약 갱신 경로에서만 실행하며 결과를 별도 판정한다.

공개본은 원본의 현장 장애 시각, 설치 경로 및 과거 Job 수량을 생략했다. 진단 ID, 명령, 판독 기준, 검증 상태는 유지한다.

## 업무 GPT에 전달할 요청

> Linux의 Issue Analyzer v0.11.52에서 v0.11.58 갱신 시 발생한 `core drift; no overwrite`를 진단하려고 한다. 아래 고정 Job의 기존 영수증과 결과만 확인해 줘. 직접 접근할 수 없다면 승인된 사내 실행자에게 아래 두 조회를 한 번에 요청해 줘. 해당 버전이 없거나 미실행이면 확인된 단계와 막힘을 알려줘. 같은 버전의 재실행, 큐 등록, 이력 초기화, 강제 설치, 파일 변경은 하지 마. 결과가 있으면 C1~C6의 변경 여부와 보존할 대상을 정리해 줘. 설치 가능 여부는 별도로 판단하고, 답변은 아래 형식으로 40줄 이내로 줘.

## 한 버전당 한 번

- Linux용 v0.4.40은 `JOB-20261223-IA-CORE-DRIFT-V0440-01` 한 건만 담는다. 프로필은 `skill-core-drift-diagnose-linux`이며 외부 인수 없이 동작한다. v0.4.39의 Viewer 요청은 이력으로만 보존한다.
- 정식 Release의 인덱스를 기존 승인된 Skill Updater 예약 경로가 처리한다. 설치 완료, 수동 갱신 또는 전체 활성화 PASS만으로 진단이 실행됐다고 판단하지 않는다. 다른 작업이 대기 중이면 기존 큐를 보존한다.
- 기존 대기 건은 최초 시작 전까지 이어받을 수 있다. 일단 시작하면 성공·실패·중단 모두 재시도 0회다. 같은 설치 경로와 영구 이력이 유지되면 재설치해도 중복 실행하지 않는다. 서로 다른 PC나 이력이 초기화된 환경을 통틀어 1회를 보장하지 않는다.
- 이 버전의 유효 기한은 2027-01-22 23:59:59 KST로 설정했다. 만료됐거나 이미 시도한 뒤 추가 진단이 필요하면 이력을 대조한 뒤 새 버전과 새 Job ID로 진행한다. 영수증이 불명확하면 먼저 기존 이력을 확인한다.
- 진단은 Issue Analyzer를 읽기만 한다. Job List에는 자체 상태와 결과를 쓴다. 대상 코드를 실행하거나 모델에 보내지 않는다. 병합·삭제·설치·무결성 검사 우회는 수행하지 않는다.

## 현장 조회

승인된 Linux 실행자가 설치된 Job List 루트에서 아래 두 명령으로 확인한다. 사내 MCP의 동일 조회 기능은 등록과 권한이 확인됐을 때만 사용한다.

```sh
python3 -B bin/job-list-core.py job-bootstrap-status --job-id JOB-20261223-IA-CORE-DRIFT-V0440-01 --compact
python3 -B bin/job-list-core.py job-result-read --job-id JOB-20261223-IA-CORE-DRIFT-V0440-01
```

1. 버전, 대상 Job ID, catalog, activation, queue, receipt, result, blocker를 확인한다. 종전 화면의 `JOB_NOT_FOUND`는 이 ID의 실행 증거가 아니다. 이번 작업은 과거 Job의 등록 상태를 변경하지 않는다.
2. `DUPLICATE_SKIPPED`이면 기존 결과부터 확인한다. `query_status=OK`, `run_reconciliation=RUNNER_RECEIPT_MATCH`, 같은 `job_run_id`, 성공 영수증과 결과, C1~C6 여섯 행을 모두 확인해야 진단 PASS로 판정한다. 중단 흔적만 있거나 서로 다르면 판정 보류 후 기존 이력을 회수한다.
3. `SUCCESS`는 진단 완료를 뜻한다. 이 Job의 `install_status`는 `NOT_RUN`이다. 원래 갱신 장애의 traceback은 사내에서 해당 갱신 실행과 대조한다. `latest_trace_stage`는 최신 설치 로그의 단서이므로 실행 일치 확인 전까지 당시의 차단 단계는 UNKNOWN이다.

## 여섯 파일의 판독

각 행의 첫 값은 사내 설치본 자체의 `PACKAGE_CONTENTS.sha256`와 비교한 결과다. 두 번째는 공개 v0.11.58의 고정 경로와 해시를 기준으로 한다. 공개본과 다른 파일이 모두 사내에서 수정됐다고 추정하지 않는다.

| ID | 경로 | 공개 v0.11.58 | 현장 확인 |
|---|---|---|---|
| C1 | scripts/ia_anchor_quality.py | 없음 | Anchor 품질 검사와 대체 구현 |
| C2 | scripts/ia_causal_backtrack.py | 없음 | 인과 역추적과 종료 조건 |
| C3 | scripts/ia_log_anchor.py | 있음 | 근거 추출과 C1·C2 참조 |
| C4 | scripts/ia_pipeline.py | 있음 | 호출 순서와 연결부 |
| C5 | skillsilent/.gate-debug.log | 없음 | 파일 존재와 목록 등재만 확인. 내용 열람 금지 |
| C6 | tests/test_anchor_quality_v01153.py | 없음 | 사내 회귀시험의 보존 필요성 |

- `ADDED / CHANGED / MISSING`은 각각 설치 목록 밖 추가, 내용 변경, 목록 파일 누락을 뜻한다. `SAME / ABSENT`는 각각 목록 일치, 목록과 파일 모두 없음을 뜻한다. `LOG_UNREAD / UNKNOWN`은 확정하지 않는다.
- `LOCAL_ONLY / DIFFERENT`는 각각 공개본에 같은 경로가 없거나 내용이 다르다는 뜻이다. `static_imports`만으로 실제 호출이나 기능 동등성을 확정하지 않는다. `cached_zip=MATCH`일 때만 현장 캐시와 공개 ZIP의 일치가 확인된다.
- `REVIEW_LOCAL_CHANGES`이면 코드·시험을 보존하고 사내 원본, 현재 파일, 공개본의 차이를 비교할 대상을 지정한다. 원본이 없으면 기준본 부재를 명시한다.
- `REVIEW_LOG_ONLY`이면 C5의 생성 주체와 보관 위치를 확인한다. 삭제나 예외 규칙 추가는 보류한다.
- `NO_DRIFT_IN_SCOPE`이면 이 여섯 경로에서 확인한 범위만 보고하고 원래 실행의 차단 단계를 대조한다. 전체 트리의 무결성이나 설치 성공을 의미하지 않는다.
- `INCOMPLETE`이면 `reason_codes`와 확인하지 못한 항목을 회신한다. 동일 Job을 다시 실행하지 않는다.

## 회신 양식

```text
입력  r0003 / Job List 버전 / 대상 Job ID
상태  설치 여부 / 접수 / 큐 / 실행 영수증 / 결과 일치 여부
진단  PASS | FAIL | NOT_RUN / result_code / reason_codes
근거  C1~C6 각 두 값 / static_imports / cached_zip / latest_trace_stage / 당시 실행 일치 여부
보존  코드·시험·로그 별 확인 필요 사항
범위  Issue Analyzer 설치 NOT_RUN / 사내 증거 위치 / 확인 한계
다음  막힘 한 줄과 담당자가 할 행동 한 가지
```

사내 증거 위치와 실행 식별자는 사내 회신에만 남긴다. 외부에는 승인된 비민감 요약만 전달한다. 코드·로그 본문·토큰·내부 경로는 보내지 않는다.

## 검증 근거와 후속 범위

- 기준 [Job List v0.4.39](https://github.com/wonhwipark/L1Work/commit/9ba5c2697c2e08d010154a919bcbd545b3571c9e) · [Issue Analyzer 공개 v0.11.58](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261223-issue-analyzer-01158)
- 정식 Release `job-list_v0_4_40_1223.zip` · 330,390 bytes · SHA-256 `93f1f97b2c174ffcf96252ea2bd745ee478709c3cad397bc5266d2964cffa15d`
- 공개 v0.11.58 ZIP의 SHA-256은 `4ee62f38b4a8a0dc65b314c8c8d9421b5b6815fb434fa9a6ad260d64817cd00b`이다.
- 자체 시험 PASS. 격리 Linux에서 ZIP의 CRC·해시 목록 및 설치 후 해시 검증, 회귀시험 24건, Skill Updater v0.5.45의 설치·예약 후처리 경로를 검증했다. 합성 v0.11.52에서 여섯 경로 차단을 재현했고 기존 설치본을 보존했다. v0.4.40의 첫 진단은 `REVIEW_LOCAL_CHANGES`였으며 후처리 반복과 동일 버전 재설치 후에도 해당 실행 영수증은 한 건이었다. 이 결과는 사내 실측값과 구별한다.
- 격리 환경의 공통 자체 점검에 `l1-study-mcd` 로컬 프로필 부재와 점검 시 실행 중 표시 없음 경고가 남았다. 실제 cron, 모바일 MCP, 현장 v0.11.52 및 운영 적용은 NOT_RUN이며 독립 리뷰는 POST_RELEASE_PENDING이다. [정식 Release](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261223-job-list-0440) 및 [성공 Actions 실행](https://github.com/wonhwipark/L1Work/actions/runs/51113735168)에서 검증된 ZIP, 인덱스, 체크섬을 공개 경로에서 재다운로드하여 일치함을 확인했다. 기존 다른 자산 20개를 그대로 보존했다. 사내 설치와 Job 실행은 별도로 판정한다.
- 이번 r0003는 r0001의 G0 중 여섯 파일 진단을 자동화한다. 원본 이력·당시 로그 대조 및 후속 승인 확인은 별도다. 현장 결과를 판정한 뒤 승인된 경우에만 별도 전달된 원본 통합 가이드 r0001의 G1 격리 통합과 G2 검증 기준을 재사용한다.
