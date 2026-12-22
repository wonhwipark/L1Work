# Job List v0.4.40 · Once 및 MCP 결과 조회 디버깅/수정 인계

r0001 · 2026-12-23 KST · JOBLIST-NRTX-20261112-001
업무 GPT → 승인된 Linux 개발·MCP 담당자 전달용

## 1. 목표와 근거

Job List의 신규 버전당 Once 1건, 기존 실행 이력 보존을 유지하면서 설치·접수·실행·영수증·결과·MCP 조회를 각각 검증한다. 숫자 응답 오류를 실제 Runner 오류와 분리하고, 최초로 입증된 결함만 수정한다.

- 기준 [v0.4.40 정식 Release](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261223-job-list-0440), [고정 배포 commit f7a4c4b](https://github.com/wonhwipark/L1Work/commit/f7a4c4bc563eaf7d091e9fc7369887b5c3b0cfe6), ZIP job-list_v0_4_40_1223.zip, 330390 bytes, SHA-256 93f1f97b2c174ffcf96252ea2bd745ee478709c3cad397bc5266d2964cffa15d. 공개 ZIP 및 CRC 재확인. 격리 Linux 24개 회귀와 Updater v0.5.45 연동 PASS. 실제 MCP E2E는 별도 검증 대상.
- 고정 Job ID JOB-20261223-IA-CORE-DRIFT-V0440-01. 사용자 전달 객관식에서 설치·등록·완료·DUPLICATE_SKIPPED·SUCCESS·REVIEW_LOCAL_CHANGES를 시사하는 값은 있으나, 최초 회신의 길이가 질문 수와 달랐고 재회신 Q6/Q9/Q11에 정의되지 않은 값 4가 나타났다. 따라서 영수증/Run ID 정합성·차단 단계·실행 횟수·Agent E2E는 UNKNOWN. 실제 MCP 원본 응답은 외부에서 미확인. 코드 결함의 존재 및 수정 위치는 가정하지 않는다.
- 기존 [진단 인계 공개 r0003](L1_ISSUE_ANALYZER_V01152_TO_V01158_CORE_DRIFT_HANDOFF_PUBLIC_r0003_20261223_KST.md) 및 [공통 E2E r0002](L1_JOBLIST_LLM_MCP_END_TO_END_IMPLEMENTATION_HANDOFF_r0002_20261130_KST.md) 재사용. 기존 Viewer/RACH 등 과거 작업·영수증은 그대로 둔다.

관련 [Issue Analyzer 통합 인계 r0001](L1_ISSUE_ANALYZER_V01152_TO_V01158_CORE_DRIFT_INTEGRATION_HANDOFF_r0001_20261223_KST.md). 조회 오류 수정은 기존 대상 스킬의 운영 설치·통합과 분리한다.

## 2. 업무 GPT 전달용 수정 프롬프트

> Linux에서 설치된 Job List v0.4.40, Skill Updater, 실제 Linux MCP의 기존 read 도구 및 Agent 응답을 단계별로 대조해서 동일 Job 결과 조회의 첫 실패를 찾고, 승인된 개발 범위에서 재현·최소 수정·회귀시험·격리 검증까지 한번에 진행해줘. 소비된 v0.4.40 Job을 재실행하거나 새로 등록하지 말고 기존 증거만 읽어. G0에서 로컬 결과와 MCP 응답이 일치한다면 Agent 숫자 포맷만 고쳐. 원본 불일치라면 어느 계약에서 발생했는지 확인한 후 해당 소유 모듈만 수정해. 호스트 권한·운영 설정·LIVE 전환은 기존 승인 범위 안에서만 처리하고, 실제 새 Job/모델 실행은 이번 디버깅에서 하지 마. 최종 답변은 §7 형식으로 40줄 이내.

## 3. G0 — 기존 실행 증거로 첫 실패 위치 확인

### 3.1 로컬 결과 기준 확보

실제 설치된 canonical Job List 루트에서 읽기 전용 아래 명령만 사용한다. 동일 ID 조회이며, 명령을 실행할 수 없는 MCP Agent에는 승인된 로컬 담당자가 결과를 조회해준다. 임의 shell·경로·도구 신설로 우회하지 않는다.

```sh
python3 -B bin/job-list-core.py job-bootstrap-status --job-id JOB-20261223-IA-CORE-DRIFT-V0440-01 --compact
python3 -B bin/job-list-core.py job-result-read --job-id JOB-20261223-IA-CORE-DRIFT-V0440-01
```

- 실제 설치 VERSION, effective entry, profile/등록 상태, Updater enclosing run과 활성화 결과, queue, Runner/Worker, processed, started claim/receipt/result의 일치 여부를 대조한다. read 명령은 활성화나 복구를 수행하지 않는다. G0 동안 실행 기록·DB·파일을 수정하지 않는다.
- 고정된 공개 ZIP에서 확인한 상대 위치: scripts/skill_core_drift_linux_job.py, scripts/job_core.py, scripts/job_bootstrap_status.py, scripts/mcp_job_read_bridge.py. 진단 원본 output/skill_core_drift/v0440/latest_result.json, 시작 claim data/state/core/ia-drift-v0440.started, processed.jsonl, output/core/runs/<run_id>/job_receipts/<job_id>.json. 실제 설치본의 위치·형식은 G0에서 재확인한다.
- mcp_job_read_bridge.py의 result() 및 _drift_read()는 allowlist·ID/producer/profile, 고정된 공개 참조 해시, 원본 결과 SHA-256, processed/receipt의 job_id·run_id·status·attempts=1 및 C1~C6 enum을 검사한다. 성공하면 query_status=OK, run_reconciliation=RUNNER_RECEIPT_MATCH를 내보낸다. RECEIPT_UNREADABLE, STATE_CONFLICT, RESULT_NOT_FOUND, RESULT_UNREADABLE, RESULT_UNSUPPORTED, OUTPUT_LIMIT_EXCEEDED 등을 구분한다. 성공 영수증이나 queue DONE 하나만으로 E2E PASS로 판정하지 않는다.
- 실제 시작 횟수는 고정 ID의 claim·Runner 실행 근거와 처리 기록을 대조한다. DUPLICATE_SKIPPED는 두 번째 접수 차단 신호이며 실제 Worker가 한 번 동작했다는 별도 증거를 대신하지 않는다. 의심스러운 이력은 UNKNOWN으로 보존한다.
- bootstrap의 enclosing Updater run은 Updater 실제 기록으로 상관성을 확인한다. job_bootstrap_status.py의 compact field는 제한된 stdout tail에 붙으며 tail 전체가 유효 JSON이라고 가정하면 안 된다. 예약 활성화, 수동 update-only, 현재 Job 조회를 분리한다.

### 3.2 MCP와 Agent 비교

동일 고정 ID, 같은 관측 시점에 승인된 기존 MCP catalog/status/result 읽기 도구를 사용한다. 등록된 실제 도구 이름·버전·권한·호스트·wrapper 진입점을 확인하며 도구명을 가정하지 않는다. 승인된 범위에서 로컬 sanitized JSON, MCP 구조화 결과, Agent 표시 결과의 essential 필드를 대조한다. 결과를 넘기는 계층별로 query_status, job_id, job_run_id, run_reconciliation, result_state, runner_receipt_state, result_code, rows, cached_zip, latest_trace_stage 보존 여부를 확인한다. 원본 MCP/Agent 자료는 현장 내부에서만 비교한다.

| 최초 차이 | 다음 조치 |
|---|---|
| 설치 VERSION/실행 경로 불일치 | discovery/실효 로드 경로 확인 후 승인된 최소 보완 |
| 등록·활성·queue 불일치 | 해당 ID와 기존 기록 대조, runner/registry 소유자에게 원인 전달 |
| 로컬 원본/receipt 불일치 | 원본 보존, 시작/완료/기록 순서 재현, 잘못된 결과는 UNKNOWN |
| 로컬 정상 / MCP 미지원·누락·잘림 | 실제 MCP wrapper·allowlist·응답 상한·오류 매핑 보완 |
| 로컬=MCP / Agent만 잘못된 숫자 | Agent 출력 인코딩/검증만 보완, Job List Core 무변경 |
| 전 구간 정상 | 결함 미재현으로 기록, 기존 출력 계약이 충족되면 수정 불필요 |

## 4. G1 — 입증된 결함에 대한 수정 가이드

- 접수는 기존 canonical requests/one-shot-jobs.json과 profile 검증을 재사용한다. job_core.py의 activate_drift, 시작 claim 및 stale runner 처리(중단 UNKNOWN), worker/queue/processed lock, 실행 시도 0/1 제한을 유지한다. 동일 버전 성공·실패·중단 후 재시도 0회. 실행 전 대기만 기존 요청으로 이어받을 수 있다.
- 이전 버전의 완료 이력과 고정 결과 스키마를 다음 버전에서도 조회할 수 있어야 한다. 향후 새 ID/새 VERSION의 고정 요청을 추가하는 경우, v0.4.40의 기존 결과 경로·ID·참조 해시·profile·allowlist를 현재 실행 ID와 분리해 보존한다. drift.JOB_ID/PROFILE/ZIP_PIN 등을 새 값으로 한 번에 교체하여 이미 완료된 v0.4.40 결과가 RESULT_UNSUPPORTED 혹은 새 Job으로 표시되지 않도록 시험한다.
- 현재 bootstrap snapshot의 target ID 명시 조회, 현재 활성 요청만 요약하는 정책을 유지한다. 과거 5개 WATCHED는 레거시·이력 조회의 역할로 분리하며 현재 Job의 결과로 섞지 않는다. 잘림/미지원/권한 거부/결과 없음은 독립 오류로 표시한다.
- result_read는 기존 allowlist·허용 enum·원본 해시·Run ID 검증과 제한된 응답 크기를 유지한다. MCP는 원본을 손대지 않고 명시된 필드를 구조화해 전달한다. 권한 확대·임의 파일/명령 실행·raw log 노출·새 DB 또는 새 실행 엔진은 금지한다.
- 숫자 출력은 Agent 자연어 추론 대신 이미 검증된 JSON을 고정 mapping으로 변환한다. enum 외 값, 없는 필드, 잘린 원본은 0(UNKNOWN)으로 표시하고 모호한 숫자를 임의 매핑하지 않는다. 기존 질문 번호와 한 자리 정답을 명확히 구분한다. 가능하면 기계적 변환/검증으로 모델 호출 0회. 원본 오류가 있으면 정상 수치만으로 성공을 조립하지 않는다.
- 운영 설치본 직접 수정은 피한다. 승인된 격리 복사본에서 실제 첫 오류를 재현하고 최소 수정한다. MCP 서비스 변경이 필요하면 현장 담당자가 실제 구성·소유권·복구·권한 검토 후 승인 범위에서 처리한다. 동일 Job의 원본 결과 조회만으로 검증할 수 있는 경우 새 Job 버전을 만들지 않는다. 

## 5. G2 — Agent 확인 프롬프트 및 문자 검증 계약

다음은 **기존 조회를 다시 읽는 규격**이다. Job 실행 명령이 아니다. 실제 MCP read가 없는 경우 0만 반환하고 로컬 담당자 조회로 확인한다. 고정 ID의 Q06/Q09/Q11을 포함한 전 필드를 다음 단일 표로 반환한다.

| 항목 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Q01 설치 | 0.4.40 | 이전 | 이후 | 금지 |
| Q02 등록 | 정상 | JOB_NOT_FOUND | 금지 | 금지 |
| Q03 활성화 | QUEUED | DUPLICATE_SKIPPED | 실패 | 만료/미활성 |
| Q04 실행 | 완료 | 실행중 | 대기 | 실패/중단 |
| Q05 영수증 | SUCCESS | 실패 | 없음 | 금지 |
| Q06 결과 정합성 | RUNNER_RECEIPT_MATCH 및 같은 Run ID | STATE_CONFLICT | 영수증/결과 누락 | 금지 |
| Q07 진단 | REVIEW_LOCAL_CHANGES | REVIEW_LOG_ONLY | NO_DRIFT_IN_SCOPE | INCOMPLETE |
| Q08 캐시 | MATCH | MISMATCH | NOT_FOUND | 금지 |
| Q09 최신 차단 | SOURCE | DESTINATION | 별도 근거 있는 기타 | 금지 |
| Q10 Analyzer 활성 | 0.11.52 | 0.11.58 | 기타 | 금지 |
| Q11 실측 실행 횟수 | 1회 | 2회 이상 | 0회 | 금지 |

모든 항목에서 0=미확인/근거 부재. v0.4.40 결과의 latest_trace_stage 허용 값은 SOURCE/DESTINATION/UNKNOWN이므로 별도 근거가 없으면 3을 사용하지 않는다.
C1~C6 각각 A=로컬 manifest, B=공개 목표 비교:
- A: 1 SAME, 2 ADDED, 3 CHANGED, 4 MISSING, 5 ABSENT, 6 LOG_UNREAD, 0 UNKNOWN.
- B: 1 MATCH, 2 DIFFERENT, 3 LOCAL_ONLY, 4 TARGET_ONLY, 5 ABSENT_BOTH, 0 UNKNOWN.

반드시 다음 모양의 두 줄만 출력. 아래는 문법 예시이며 수치가 아닌 자리 설명이다. Q는 11자리, C는 6쌍이다.

```text
Q01=<숫자> Q02=<숫자> Q03=<숫자> Q04=<숫자> Q05=<숫자> Q06=<숫자> Q07=<숫자> Q08=<숫자> Q09=<숫자> Q10=<숫자> Q11=<숫자>
C1=<A>/<B> C2=<A>/<B> C3=<A>/<B> C4=<A>/<B> C5=<A>/<B> C6=<A>/<B>
```

번호 중복/누락, 자릿수, 각 문항 허용값, C 쌍 개수 및 허용값을 출력 전에 검증한다. 실패 시 같은 조회 결과에서 기계적으로 0/유효값으로 재구성한다. Job 재실행/무한 모델 재시도 금지. 사용자에게 숫자만 다시 요청해야 하면 미충족 항목만 재조회한다.

## 6. G3 — 시험 및 릴리스 결정

| 시험 | 검증 |
|---|---|
| J01 | 원본 ZIP/버전/manifest 및 기존 조회 명령 실제 진입점 |
| J02 | 현재 ID·동일 Run/receipt/result/attempts=1 대조, 잘못된 ID·해시·누락·잘림은 fail closed |
| J03 | 동일 ID 반복 조회는 원본·queue·claim·receipt 무변경, 소비 Job 재시도 0 |
| J04 | 대기/성공/실패/중단·다중 접수·동일 버전 재설치 등 tests/test_drift_once.py 전체 24개 재실행 및 보완 시험 |
| J05 | v0.4.40 기존 결과의 다음 버전 조회 호환, 레거시 CURRENT/Queue/Receipt/history 보존 |
| J06 | 로컬/MCP/Agent 구조화 결과 동일, 조회 모드·오류·최대 길이·권한·잘림 시험 |
| J07 | 잘못된 길이·값 4(금지 항목)·누락/중복 번호·C 분류 불일치 등 합성 출력 검증 |
| J08 | 기존 운영정상과 비교한 통합 회귀, 패키지/설치/복원 격리 시험 및 미실행 현장 E2E 분리 |

J06 실제 Agent에서 기존 결과를 다시 읽어 정합성 확인. 새 분석 또는 실제 모델 실행 0회. 신규 실제 Job이 필요하면 목적/근거·고정 ID/신규 버전·운영 승인으로 별도 처리한다. 신규 버전이 필요할 때 v0.4.41을 예로 검토하고 최신 정식/예약 버전 대조 후 고유 버전 선택, 한 신규 버전당 활성 Once 1건(새 고정 ID), 이미 소비된 이전 ID는 읽기 전용 이력으로 보존한다. 수정된 read 조회만 필요하다면 새 진단 실행을 위해 빈번하게 버전을 높이지 않는다. 기존 배포 보호·정식 명명·무결성·회귀·필수 리뷰 및 승인 통과 후 정식 Release까지 원샷 원칙 적용. 이 문서는 발행/운영 설치/Job 실행 권한을 추가 부여하지 않는다.

## 7. 업무 GPT 판정용 회신

40줄 이내, 원문 로그/토큰/내부 경로/업무 코드는 전달하지 않는다.

- WORK/REV, 실제 설치 Job List·Updater·MCP 버전/동작 범위
- G0 로컬/receipt/동일 Run·실측 횟수/MCP/Agent 각각 PASS·FAIL·NOT_RUN·UNKNOWN
- 최초 실패 계층 및 증거, 재현 여부, REUSE/CONNECT/MINIMAL_FIX/NO_CHANGE 판정
- J01~J08 및 기존 24개 시험 결과와 수정 파일·함수/변경 근거
- 기존 ID와 영구 실행 상태 보존 여부, 실행 횟수 증가 0, 모델 호출 0 확인
- 실제 새 버전 필요 여부 및 이유, 패키지/해시 또는 NOT_RUN, 독립 리뷰·운영 설치·E2E 별도 판정
- BLOCKER 한 줄, NEXT_ACTION 한 가지와 담당

작업 종료 기준은 실제 로컬/MCP/Agent에서 동일 기존 Job의 보호된 결과 조회와 유효한 숫자 응답을 검증하거나, 미확인 계층을 구체적으로 좁혀 해당 소유자와 수정 경계를 확정하는 것이다. 기존 Job 성공을 다시 실행해서 증명하지 않는다.
