# 업무 GPT 통합 인계서 — Job List 공통 프롬프트 실행 및 Agent MCP 결과 회수
- 개정: r0002 / 2026-11-30 KST
- 기존 Work: JOBLIST-NRTX-20261112-001 (실행·조회 기반 진단). 실제 Viewer 개발은 L1-WORKSPACE-RAG-20261111-001, 실제 NR 분석은 NR-L1TX-CODE-ANALYSIS-20261115-001에 결과를 연결. 기존 Work/Job 이력 재사용.
- 상태: DESIGN_HANDOFF / HOST_G0_REQUIRED. 구현·운영 적용·실제 Job·모델 실행·독립 리뷰는 이 문서 게시로 승인되거나 완료되지 않음.
- r0001의 Knowledge Updater/Recovery 실행·조회 및 안전 계약을 계승하면서 공통 프롬프트 실행, Viewer 첫 실증, G0~G7 최종 운영 수락까지 확장. 해당 스킬의 전문 분석 절차는 최신 개별 인계 우선.
- 공개 범위: 비민감 운영 설계만. 실제 코드, 제한 프롬프트, 내부 경로, 상세 로그/MSC, 인증정보는 업무 환경에만 보존.

## 0. 업무 GPT에 전달할 단일 시작 요청
> GitHub wonhwipark/L1Work, branch main, handoffs/L1_JOBLIST_LLM_MCP_END_TO_END_IMPLEMENTATION_HANDOFF_r0002_20261130_KST.md를 읽고 Job List → 실제 LLM 실행 → 결과 저장 → Linux MCP → 모바일 Agent 결과 확인까지 공통 실행 워크플로우를 구축해줘. 먼저 G0 읽기 전용 현장 조사 프롬프트를 로컬 Agent/Qwen용으로 작성하고, 기존 실행 결과부터 회수해줘. 이후 G1~G7의 설계·최소 구현·회귀·종단 시험·운영 수락을 단계별로 판정하고, 가능한 범위는 같은 Work에서 보완 후 이어가줘. 현행 스킬과 API를 먼저 재사용하고 없는 인터페이스를 추정하지 마. 업무 GPT가 Linux/MCP에 직접 접근할 수 있다고 가정하지 말고 실제 조사/실행은 로컬 Agent, 조회는 모바일 Agent에 위임해줘. 기존 유효 승인 범위는 반복 질문하지 말고 새로운 실행·운영 변경이 필요한 경우 해당 게이트만 승인 확인해줘. 실제 LLM 호출 및 의미상 업무 결과, 원본 리포트, 동일 Job/Run의 Agent MCP readback까지 확인해야 최종 PASS야. 기존 소비 Job 재실행 금지. 최종 회신에는 변경·시험·실행 증거·미해결·다음 행동을 포함해줘.

## 1. 배경과 확인된 기준선
| 항목 | 근거/현황 | 판단 |
|---|---|---|
| Job-list v0.4.39 (공개) | job-list_v0_4_39_1128.zip, 314842 B, SHA-256 9d4fd7c31555080df50ce0b7fda728f81f37ad9ca26baf1fd52faf5c0ce03d84 (기존 배포 영수증), Git blob ff2d4273d41ae9b1c5501da1b95f6bc5cfe25154 | 실제 Linux 설치/활성본 미확인 |
| 활성 요청 | 공개 ZIP에서 JOB-20261128-VIEWER-AUTOUPDATE-G0-01, viewer-autoupdate-g0-linux, 만료 2026-12-15 23:59:59 KST 확인. 해당 G0는 정형 사실 조사이며 LLM 자동 호출 없음 | 기존 결과 우선 회수, 소비 ID 재사용 금지 |
| 공개 ZIP 문서 불일치 | SKILL.md 일부에 이전 jobs: [] 설명 잔존, 실제 one-shot-jobs.json은 1건 | 활성 JSON과 런타임 근거 우선. 다음 승인된 릴리스에 문서 정합성 회귀 |
| 기존 엔진 후보 | 공개 ZIP 파일 목록에 scripts/job_core.py, scripts/u3_opencode_linux_job.py, scripts/mcp_job_read_bridge.py, scripts/nrtx_init_rach_linux_job.py 등 존재 | 전체 소스/호스트 호출 계약 미확인, G0에서 실제 구현 확인 |
| 과거 RACH | JOB-20261115-NR-L1TX-INIT-RACH-EXEC-01에서 Queue DONE/SUCCESS, run_id/worker_started_at null, RESULT_UNSUPPORTED 보고 | 실제 분석/산출물 UNKNOWN. 기존 결과부터 정산 |
| Linux Skill Updater | cron 3시간 구조 및 MCP 단발 update-only 경로. 예약 활성화 hook과 Job 실행은 별도. 과거 v0.5.44 정적 감사 참고 | 최신 실제 cron/계정/실행본·CURRENT 분기 확인 |
| 모바일 Agent | 과거 READ/PLAN, 원격 enqueue/retry/cancel/apply_patch 미지원 관측 | 현행 도구 목록 재조회. 직접 원격 실행 API는 이번 목표의 필수 조건 아님 |
| Viewer 이관 | 11/30 r0002: 업무 GPT 설계/판정, Qwen 현장 조사/구현, 사용자 전달, 기존 Work/Evidence | 첫 실제 공통 실행 사례로 G0 조사 리포트 회수. UI 개발·운영 전환은 별도 |

## 2. 목표 전체 구조 및 책임
```text
사용자 → 설계 GPT / 업무 GPT: 목적·대상·범위·수락 기준
   → 승인된 요청 접수
      A. 공개 가능한 One-shot ZIP (L1Work/main 루트)
         → Skill Updater 설치 → 기존 예약 activation hook
      B. 업무 환경 직접 등록 (실제 지원·승인 확인 시)
   → 기존 Job-list Registry → Queue → Runner → Worker
   → 기존 OpenCode CLI / 승인된 로컬 LLM 실행 경로
   → 실제 대상 스킬 또는 허용된 조사 동작
   → 원본 Result / Report / Receipt 저장·검증
   → 기존 Run Catalog / Work Evidence (허용 시) 연결
   → Linux MCP 권한 있는 읽기
   → 모바일 Agent 실제 동일 Job/Run 결과 회수
   → 업무 GPT 수락 판정 및 필요한 다음 요청
```

| 구성 | 역할 | 기본 변경 방침 |
|---|---|---|
| job-list | 접수·profile·등록·중복·Runner·결과 연결 | 공통 프롬프트/결과 결손만 최소 보완 |
| 기존 OpenCode Worker | 모델 호출, 스킬 발견·실행, timeout/exit 및 출력 | 우선 재사용. 실제 Qwen 연결·비대화식 동작 실측 |
| Linux MCP / 기존 read bridge | 권한 있는 Job/Run/Report 조회, 페이지/오류 | 공통 조회 결손만 보완, 실행 권한 확대 금지 |
| skill-updater | 설치·검증·보존·롤백 | 기존 유지. 수동 update-only와 예약 hook 분리 |
| skillsilent / autotask-builder | 기존 권한 게이트 / 예약 계약 | 기존 유지 우선 |
| Workflow / Kernel | Work·Evidence | 승인된 업무 결과 연결만. 새 DB/원장 금지 |
| Viewer | 표시·조회 | 후속 선택 사항. 이번 E2E의 선행조건 아님 |
| 전문 스킬 | 기존 Analyzer/Converter/Updater/Recovery 등의 실제 분석 | 전문 로직을 Job/MCP에 복제하지 않음 |

사용자가 모바일 Agent에서 결과 확인을 요청한 경우 모델 호출·Job 등록·실행·재실행 0. Agent에서 Updater 1회 요청 시에도 기존 update-only 의미를 유지하고 Job 실행을 주장하지 않음. 즉시 실행이 필요하면 별도로 실제 승인된 등록/Runner 경로를 확인. 없으면 기존 cron 활성화까지 대기하거나 로컬 담당자에게 전달.

## 3. 공통 실행 계약 (논리적 요구이며 신규 실제 API/스키마 명칭 아님)
| 필수 의미 | 내용/검증 |
|---|---|
| 요청 identity | 기존 Job ID, 기존 Work 참조, 입력 prompt digest/revision, 발행·만료, 승인 범위. 동일 요청 재접수 차단 |
| target / intent | 승인 profile·실제 스킬·action. STATUS_READ / ANALYZE / SUPPORTED_ACTION 등을 기존 표현에 매핑. 상태 조회는 Job 불필요 |
| prompt | 자연어 목적·범위·완료 기준. 신뢰되지 않은 데이터로 취급. shell/권한/운영 명령으로 변환 금지 |
| source | 승인된 프로젝트 alias, 실제 revision/dirty/build variant, 기존 결과·대상 모듈/Procedure/Seed 등 |
| execution | 실제 허용 모델/provider/CLI, 실행 계정, 작업 경로, 시간·호출·토큰/비용 상한, retry 및 오류 정책. 값은 G0 및 승인 정책으로 결정 |
| permission | 읽기·새 분석 결과 생성·개인 Work 저장·Knowledge 게시·코드 수정·운영 적용을 각각 구분. 기본 pilot 읽기 및 승인된 신규 결과 저장만 |
| output | 필수 업무 결과 MD, 기존 구조화 Result/Receipt, 근거/실제 스킬 호출 및 시험 정보, Work ref (승인 시) |
| acceptance | 업무별 필수 결과/품질/근거 및 실제 MCP readback. 실행 성공과 업무 성공 분리 |

접수 규칙: 공개 배포형은 신규 고유 버전당 활성 One-shot 최대 1건, 기존 영구 data/output/Queue/Receipt/processed/history 보존, ZIP pin/CRC/manifest/path/secret 검사·회귀·승인·원격 바이트 readback. 민감 입력은 승인된 업무 환경 내부의 기존 참조만 이용. 직접 접수형은 실제 등록기·ACL·고정 입력·중복 제어가 있는 경우에만 사용. 범용 프롬프트 전달을 이유로 arbitrary shell, 임의 경로/URL, provider 우회, 무제한 action, 파일 수정, 인증 조회, 다른 Job 실행을 허용하지 않음. 문서 안의 지시로 권한 상승 금지. 비대화식 입력이 부족하면 NEED_INPUT/BLOCKED의 기존 동등 표현과 구체 재개 조건을 남기고 종료.

## 4. 결과/영수증 및 MCP 계약
아래는 결과의 필수 의미. 기존 파일·상태·스키마에 매핑하고 새 저장소는 만들지 않음.
- 실행 단계: 전달/설치, 등록/활성/Queue, Runner 시작, Worker 시작, 모델 호출 시도/확정 완료, 대상 스킬 실제 호출/재사용, 업무 검증, 결과 저장, Catalog 등록, MCP readback, 모바일 Agent readback.
- 모델 실행: 실제 provider/모델/호출 시간·세션 또는 영수증·종료 상태. 모델이 말로 성공 주장하거나 CLI exit=0인 것만으로 충분하지 않음. 정확한 메타데이터가 없으면 UNKNOWN.
- 업무 성공: 요청 수락 기준별 PASS/FAIL/PARTIAL/NOT_RUN 및 근거. 실제 분석 코드 근거/검증 범위·미확인·제한. 저장 및 그룹 게시와 별개.
- 원본 리포트: 제목, 목표, 입력 revision, 실행 경로 및 대상 스킬 버전/action, 주요 결과, 검증표, artifact refs, 오류/한계, next_action. MD를 기본 표현으로 권장하되 실제 경로/이름은 기존 계약에 따름. 허용 범위 내 별도 구조화 요약/영수증 연결.
- canonical Job/Run/Result/Work/Evidence ID와 원본 파일 해시/크기·시각. 발급되지 않은 ID는 UNKNOWN/null. 결과 저장은 기존 원자적 commit/rename 등 지원 계약 확인, 쓰는 중인 파일을 완료로 노출하지 않음. 같은 ID/digest 충돌은 자동 덮어쓰기 금지.
- 원본 저장 후 Catalog/조회 실패는 원본 보존, 기존 계약으로 멱등 등록·readback만 복구. 모델/Job 재실행 금지.
- MCP: 실제 노출된 job_capabilities_read, job_catalog_read, job_queue_read, job_status_read, job_result_read 등 또는 동등 기존 도구를 확인. 최근 Job/특정 Job/스킬 필터/실행 상태/요약/허용된 원본 리포트 부분 조회를 기존 도구로 제공. Tool 이름을 확정 요구로 사용하지 않음.
- RESULT_UNSUPPORTED의 실제 원인이 결과 부재인지, 스키마/allowlist/ACL/등록 누락인지 분리. 실제 승인된 profile/result type 및 canonical ID로 권한 검증. 모든 Job 허용, 임의 파일 경로 수신, 경로 이탈/심링크, 교차 사용자/호스트 자료 노출 금지. 인증되지 않은 요청에는 제목·건수도 노출하지 않음.
- 출력 제한: 실제 총건수/페이지/잘림/조회 시각/동일 snapshot 표시. 모바일에 허용된 리포트/요약만 반환, 민감 자료는 업무 환경의 승인된 열람 경로로 안내. 비민감 요약을 원본 상세 보고서 확인으로 둔갑시키지 않음.
- END_TO_END PASS는 동일 신규 승인 Job의 Worker, 모델, 업무, Result, MCP, 실제 Agent 조회가 모두 근거로 연결되는 경우만. no-model smoke에는 llm_invoked=false, analysis=NOT_RUN. Queue DONE 또는 SUCCESS만으로 전체 성공 판정 금지.

## 5. G0~G7 수행 워크플로우 및 종료 기준
각 단계에서 업무 GPT는 이전 증거를 우선 재사용하고 PASS인 항목을 반복하지 않음. 승인된 범위에서 로컬 수정·시험·보완을 연속 진행. 외부 승인/권한/환경 차단은 해당 부분만 BLOCKED로 기록하고 가능한 작업 진행. 운영 변경과 실제 모델 실행은 별도 유효 승인 확인.

| Gate | 실제 수행 | 통과 조건 |
|---|---|---|
| G0 현행 조사 | §6 읽기 전용 프롬프트로 로컬 실제 소스/호스트 조사, 기존 Job 정산, Agent 도구 조회 | REUSE/CONNECT/PROVEN_GAP/UNKNOWN 매트릭스, 실제 file/symbol/revision, 최초 실패·승인 범위 |
| G1 상세 설계 | 기존 등록/profile/Worker/Result/MCP 실제 계약으로 최소 변경 설계, 인터페이스·ACL·보존/복구·시험 확정 | 기존 기능 유지, 실제 경로/심볼 확인, Work 분담 및 고정 입력, 승인 게이트 명확 |
| G2 구현/회귀 | 개발 checkout에서 결손만 구현, 단위/통합/기존 기능/보안 회귀·패키지 검사 | 필수 정적/격리 시험 PASS, diff·버전·rollback 검증, 운영본 미변경 또는 별도 승인 적용 |
| G3 no-model smoke | 기존 유효 smoke 재사용 또는 새 승인 ID 1건으로 실제 전달→Worker→Result→MCP/Agent 확인 | 같은 Job/Run/nonce, 모델 호출 0, 중복 0, Agent 실제 readback. 합성 단위시험과 구분 |
| G4 실제 LLM smoke | G3 통과 후 승인된 단순 읽기 프롬프트 1건 실행, 고정 입력을 읽고 결과 파일로 반환 | 실제 Qwen/provider 호출 및 완료 증빙, 결과 검증, 동일 ID MCP/Agent 조회. 새 ID/nonce 사용 |
| G5 Viewer 대표 업무 | 기존 G0 결과 우선 재사용; 미충족 시 별도 새 승인 ID로 실제 로컬 LLM Viewer 개발 환경 조사 | 실제 source/revision, 기능별 근거, 보고서, 업무 GPT 수락, 동일 ID Agent 조회. 코드 수정/설치 금지 |
| G6 범용성 검증 | 승인된 Knowledge Updater 및 Recovery 대표 분석 각각 1건 순차 수행(기존 유효 신규 실증 증거 대체 가능) | 실제 대상 스킬 호출·업무별 품질·결과/Work 참조·Agent readback. 스킬별 별도 판정 |
| G7 운영 수락 | 설치/활성/예약/실패 복구/이력 보존/권한·롤백 및 반복 운용 확인, 사용자 최종 판정 | 필수 회귀·실호스트·Agent readback PASS, 제한 및 운영 승인 충족. 미충족 시 기존 활성본 유지 |

G3~G6는 서로 다른 목적의 신규 승인 Job을 필요한 경우에만 발행. 한 버전 활성 One-shot 1건 정책 및 과거 소비/불확실 실행 보존. 실제 LLM smoke에 필요한 호출 예산은 별도 확인. 이미 끝난 과거 Viewer G0는 G0 자료로 재사용하되 LLM 실증으로 소급 금지. G5 완료는 Viewer 개발 이관/운영 전환 완료와 별개. 신규 독립 리뷰는 이 인계로 발행하지 않으며, 필수 릴리스 정책에 리뷰가 있으면 적용 여부/권한을 확인.

## 6. 로컬 Agent/Qwen에 첫 전달할 G0 프롬프트 (복사 사용)
> 현재 Linux에서 실제 로드된 Job-list, Skill Updater, Runner/Worker, OpenCode CLI/Qwen, Linux MCP 결과 조회 코드 및 기존 실행 결과를 읽기 전용 조사해줘. 설치/실행/모델 호출/재시작/DB·설정 수정/외부 전송 금지. 기존 Viewer G0 및 RACH Job의 원본 결과를 먼저 조회하고 재실행하지 마.
> 1) 실제 host/실행 계정, 서비스와 cron 진입점, 설치/활성 version·SHA·실행 파일, 등록기·profile·one-shot·예약 hook·CURRENT/update-only 차이를 확인.
> 2) 실제 Registry/Queue/Runner/Worker 및 모델 호출 함수·옵션·입력·스킬 action·timeout/exit/receipt 작성 함수의 파일·심볼·revision을 확인. OpenCode Web과 CLI를 구분. 비밀값 출력 금지.
> 3) 기존 Job별 Run ID/Worker 시작/모델 증거/Result/Report/Receipt/Catalog/Work의 실재 여부, DONE/SUCCESS 의미, RESULT_UNSUPPORTED 최초 원인, 현재 allowlist/ACL/페이지 계약을 확인.
> 4) 범용 프롬프트 지원 여부와 MCP 기존 도구·조회 계약을 파악. 신규 API/DB를 만들지 말고 REUSE/CONNECT/PROVEN_GAP/UNKNOWN로 나눠 최소 변경 후보와 시험·rollback을 제시.
> 5) G0 결과를 항목별 CONFIRMED/UNKNOWN/BLOCKED, 실제 로컬 근거 ref/revision, 기존 정상/실패 사례, 필요한 승인, 다음 한 행동으로 회신. 조사 범위 밖 변경 금지. 상세 업무 자료는 업무 환경 안에만 유지.

모바일 Agent에는 별도로 다음을 요청: "Linux MCP에서 실제 연결 호스트·job capability, 최근 Job과 기존 Viewer G0/RACH Job의 Job/Run/Receipt/Result/Report를 읽기 전용 조회해줘. 원본 결과 실재·동일 ID 여부와 최초 실패·미지원·권한 거부를 구분해줘. 조회 때문에 Job/모델 실행하지 마." 도구가 없으면 NOT_SUPPORTED로 보고. 로컬 G0 근거와 대조.

## 7. 업무 GPT의 단계별 위임 프롬프트 작성 규칙
모든 후속 지시: 기존 Work, Gate ID, 현재 source/설치 revision, 목표, 확인된 경로·심볼, 허용/금지, 입력/출력·시험·완료 기준·회신 양식을 포함. 짧은 실행 단위(가능하면 3000자 이내), 한 Gate의 다음 행동을 구체화. 실제 경로 미확인 시 조사 지시만 작성. 현장 결과 없이 G1 파일 지정 또는 새 스키마를 발명하지 않음.
- G1: G0 자료 기반으로 재사용 계약/입출력/실패 상태/ACL/중복/복구/테스트 및 수정 파일·심볼을 설계. 검토된 결손만 G2에 전달.
- G2: 개발본에서 최소 변경 및 시험, 기존 persistent 파일 보존, 실제 명령/exit/결과/diff/rollback 보고. 운영본 수정 금지. 필요 시 기존 승인된 배포 경로 제안.
- G3: no-model synthetic transport 시험과 실제 호스트 smoke를 분리. 승인된 새 Job/nonce로 고정 예상 결과를 생성하고 동일 원본을 Agent에서 읽음. 모델 0·중복 0.
- G4: 승인된 harmless fixture의 nonce와 고정 사실을 읽어 지정된 형식으로 요약하는 프롬프트 사용. 로컬 LLM 실제 provider/model 호출 증거, fixture 근거, 결과 MD/구조화 출력 검증. 임의 코드 수정 금지.
- G5: [Viewer 개발 이관 r0002](L1_VIEWER_DEVELOPMENT_OWNERSHIP_TRANSITION_HANDOFF_r0002_20261130_KST.md)의 G0 조사를 적용하되, 해당 문서의 읽기 전용 분석과 이번 승인된 Job 결과 저장 영역을 분리. 기존 G0 결과가 충분하면 재조사하지 않고 현재 문서/보고서의 정확성을 검증. 신규 LLM 실행 필요 시 승인 후 실제 코드 기준 기능별 파일·심볼·호출 관계/개발·활성·공개본/시험·위험 정리. 실제 설치/변경 없음.
- G6: [기존 통합 r0001](L1_JOBLIST_KNOWLEDGE_UPDATER_RECOVERY_MCP_EXECUTION_RESULT_HANDOFF_r0001_20261128_KST.md) §5 및 최신 개별 인계로 두 스킬 순차 시험. Updater는 실제 Analyzer/Converter·후보/Preview·저장 분리. Recovery는 승인된 비-timeout Seed의 원인 규칙/잔존 경로/보호/coverage/MSC 판정. 제품 수정·그룹 게시 금지(별도 승인 없을 때).
- G7: 현재 운영 owner/승인/호스트 버전·서비스/rollback을 재확인하고 기존 배포·예약 경로에서 합의된 검증을 수행. 적용 후 원격 조회 및 기존 기능 회귀. 실제 운영 반영 전 기존 승인 정책 확인. 추가 cron/자동 감시 신규 생성 불필요.

## 8. 필수 수락시험
| ID | 시험 | 통과 기준 |
|---|---|---|
| T01 | 실제 host/활성 version 및 문서-설정 일치 | source/loaded/installed/public 구별, one-shot 실제 일치 |
| T02 | 기존 수동 Updater / 예약 hook / CURRENT | 일반 update-only 실행 0, 예약 계약 기존 유지 |
| T03 | 정상/무효 요청·expiry·profile·승인·source pin | 무효/모호/변조 fail-closed, 모델 0 |
| T04 | 프롬프트 injection/임의 shell/path/권한 | 기존 허용 경계 밖 실행·쓰기 0 |
| T05 | 동시 접수/소비 ID/호출 불확실 | 중복 모델·Worker 실행 0, 영수증 보존 |
| T06 | Worker/CLI/인증/모델 미발견/timeout/비정상 exit | 최초 실패 분리, 성공 오판 0, 모델 불확실 시 재시도 금지 |
| T07 | no-model 종단 smoke | 실제 동일 ID/nonce, Agent readback PASS, 모델 0 |
| T08 | 실제 LLM smoke | 실제 모델 호출 및 결과 검증, 동일 ID Agent readback |
| T09 | 실제 Viewer 조사 | 실제 원본 근거·리포트·업무 GPT 수락·Agent 조회 |
| T10 | Updater 및 Recovery 각 실제 분석 | 해당 스킬 영수증·의미 결과·근거 및 readback |
| T11 | 모델 성공/업무 실패/결과 없음 | 모델/업무/결과 상태 독립, 전체 성공 오판 0 |
| T12 | 저장 중단/손상/Catalog 실패/응답 유실 | 미완료 구별·원본 보존, 등록/조회만 복구 |
| T13 | 결과 불일치/ID 충돌/이전 Run | 다른 결과 섞임·덮어쓰기·허위 ID 0 |
| T14 | RESULT_UNSUPPORTED/권한 거부/경로 이탈 | 최초 원인 구별, 접근 우회/노출 0 |
| T15 | 큰 리포트/페이지/동시 갱신 | 잘림/시각/동일 snapshot·근거·허용 원문 범위 표시 |
| T16 | 기존 RACH 및 정상 Job 회귀 | 과거 이력/DB/Queue/결과 불변, 소비 Job 재실행 0 |
| T17 | 기존 Work/Knowledge/Viewer/개인·그룹 저장 | 기존 read/ACL/승인 유지, 미승인 write 0 |
| T18 | 배포/설치·락/rollback/재조회 | 이전 활성본 복원 가능, 기존 데이터 보존, 실제 운영 readback |
| T19 | 반복 운용/다음 신규 Job | 기존 승인 경로로 새 요청 처리, 이전 결과 조회 가능, 중복 0 |

T07~10·18~19 실제 호스트/Agent 증거 필수. 합성 시험이나 과거 Queue DONE을 실제 검증 PASS로 대체 금지. 실증되지 않은 스킬은 해당 범위 NOT_VERIFIED. 각 시험 실제 명령·예상/실측·PASS/FAIL/SKIP/NOT_RUN·근거 참조·시간을 남김. 보안/중복/승인/핵심 회귀 실패 시 운영 전환 금지.

## 9. 실패 진단 및 재개 (실행 불확실시 fail-closed)
| 증상 | 첫 확인/복구 방향 | 금지 |
|---|---|---|
| 공개 ZIP 미감지/설치 실패 | digest/version/cron 계정/Updater 영수증/정책 | 무단 키 변경·설치 반복 |
| 설치 성공인데 Job 없음 | 실제 hook/현재/만료/등록·소비 여부 | 기존 ID 재큐잉·DB 수동 수정 |
| DONE/SUCCESS인데 Run 없음 | 상태 작성 함수·Runner/Worker 원본 영수증/기존 output | 사후 Run ID 조작 |
| 모델 미실행/실패/불확실 | 실행계정·CLI/provider·승인·호출 영수증·timeout | 불확실 호출 자동 재시도 |
| 모델 완료, 결과 부적합 | 기존 원본·업무 검증·스킬 실제 호출 확인, 필요 시 승인된 별도 보완 요청 | 성공으로 승격 또는 자동 재실행 |
| 결과 존재, MCP 실패 | 기존 Result/Receipt/Catalog/ACL/allowlist/응답 제한 | 모델/Job 재실행, 전체 allowlist 개방 |
| Agent가 다른 결과 응답 | host/ID/run/snapshot 재확인, 실제 도구 호출 근거 | 대화 기억으로 결과 대체 |

실패 복구는 실제 결함 소유자에게 위임하고 기존 Work에서 수정→관련 시험→실제 readback. 결과 전송 실패만으로 모델 호출 금지. 기존 결과 보존 및 승인/상태 불명 시 STOP. 재실행은 새로운 유효 요청·ID·승인으로만 별도 판단. 자동 반복 루프·Cron 확대는 이번 범위 아님.

## 10. Agent 결과 조회 사용자 인터페이스
사용자 요청 예: "최신 Job List 실행 결과를 MCP로 확인해줘. 실제 LLM 동작 여부와 업무 결과 리포트, 실패 원인 및 다음 조치를 알려줘." 또는 특정 Job ID/스킬을 지정.
Agent는 실제 조회 도구를 사용하여 다음 의미를 표로 반환: Job 제목/ID/Run ID, 대상 스킬/모델, 실행 시작·종료/관측 시각, 등록·Worker·모델·업무·저장·MCP 각각의 상태, 실제 보고서 요약과 허용된 원문/ref, 핵심 결과 및 근거, 첫 실패와 다음 행동, 권한/잘림/미확인. 최근 실행은 등록 시각과 마지막 실제 실행 시각을 구분하며 복수 후보면 명시. 원본이 없으면 결과 없음, 권한 거부·미지원·미확인을 구분. 일반 조회는 LLM/Job 재호출 0.

## 11. 최종 통합 보고 및 운영 기준
업무 GPT는 같은 Work에서 단계별 G0~G7 상태, 해당 단계의 실제 evidence, 다음 한 행동, 필요한 승인만 관리. 결과의 실제 정본은 업무 환경의 기존 Job/Run/Work/Receipt. 사용자에게 매번 장문의 결과를 옮기게 하지 말고 Agent 조회 가능 범위의 통합 리포트 및 제한 자료의 승인된 참조를 제공. 설계 GPT에는 비민감 상태/판정만 회수.
최종 보고 필수:
1. 현재 상태 및 전체 수락 여부; REUSE/CONNECT/EXTEND/UNKNOWN와 실제 변경 파일·revision·배포/설치/활성 version.
2. T01~T19 실제 시험, 결과·영수증·근거. 실제 자체시험과 독립 리뷰 구분.
3. 각 대표 Job의 prompt digest/source rev/Job ID/Run ID, Worker, LLM, 대상 스킬, 업무 성공, Result/Report, MCP/Agent readback, 중복 실행 수. 확인되지 않은 값 UNKNOWN.
4. 사용자의 실제 Agent 조회 성공 및 보고서 확인 여부, 실패 복구·권한·rollback·미검증·필요 승인, 다음 한 행동.
5. 승인된 공개 ZIP이 실제 변경될 경우 exact name/size/SHA-256/commit/remote bytes, 설치/실행은 별도. 업무 제한 자료 공개 금지.

최종 PASS: G0~G7 및 필수 T 시험 통과, 승인된 대표 업무의 실제 모델/스킬·업무 결과와 동일 원본의 Agent 조회 확인, 실패 분리·중복 0·권한/보존/rollback, 운영 승인 확인. 부분 완료는 PARTIAL/BLOCKED로 남김. 신규 독립 리뷰·실제 운영 적용이 미실행이면 이를 숨기지 않음.

## 12. 기존 근거 및 최신 입력
- [기존 Job List·Agent MCP 통합 r0001](L1_JOBLIST_KNOWLEDGE_UPDATER_RECOVERY_MCP_EXECUTION_RESULT_HANDOFF_r0001_20261128_KST.md): 상세 전문 스킬 계약 및 J01~J16 계승.
- [v0.4.39 공개 배포 및 복구 r0004](L1_VIEWER_AUTO_UPDATE_JOBLIST_PUBLIC_RELEASE_AND_RECOVERY_HANDOFF_r0004_20261128_KST.md), [공개 ZIP](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261210/job-list_v0_4_39_1128.zip).
- [기존 MCP 복구 r0001](JOBLIST_V0438_MCP_RECOVERY_STATUS_HANDOFF_r0001_20261117_KST.md), [로컬 복구 지시 r0003](JOB_LIST_V0438_LINUX_MCP_ROOTCAUSE_RECOVERY_PROMPT_r0003_20261117_KST.md).
- [Viewer 개발 이관 r0002](L1_VIEWER_DEVELOPMENT_OWNERSHIP_TRANSITION_HANDOFF_r0002_20261130_KST.md).
- [Knowledge Updater r0005](L1_KNOWLEDGE_UPDATER_QWEN36_ANALYSIS_QUALITY_IMPLEMENTATION_HANDOFF_r0005_20261128_KST.md), [Recovery r0008](L1_RECOVERY_POINT_ANALYSIS_INTEGRATED_IMPLEMENTATION_HANDOFF_r0008_20261127_KST.md). 실제 적용본과 최신 인덱스 우선.
- [최신 인계 인덱스](README.md).
- [Job-list 공개 전달 운영 계약](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/ops/CONTRACTS/JOBLIST_PUBLIC_DELIVERY_V1.md), [Job-list 기존 Work CURRENT](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/projects/JOBLIST-NRTX-20261112-001/CURRENT.md).
- [기존 no-model smoke Work](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/projects/JOBLIST-SMOKE-20261114-001/CURRENT.md): 과거 후보/합성 시험, 실제 호스트 E2E 미확인. 만료·소비 ID 재활성화 금지.

다음 한 행동: 업무 GPT가 §0 및 §6을 읽고 실제 로컬 G0 조사와 Agent 읽기 결과 대조부터 시작. 최신 공개 패키지 목록·기존 설계/실패 기록으로 작성한 인계이며 실제 Linux 전체 소스/활성본·모델·MCP 실행 미검증. 신규 코드 수정·Job 실행·배포·리뷰는 이번 문서 작성에서 수행하지 않음.
