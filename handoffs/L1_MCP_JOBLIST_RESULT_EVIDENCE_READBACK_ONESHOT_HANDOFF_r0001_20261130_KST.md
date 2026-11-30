# Linux MCP · Job-list Result/Evidence 조회 원샷 조사·보완 인계

- 개정: r0001 / 2026-11-30 KST
- 대상: Linux 로컬 Agent(Qwen/OpenCode), Linux MCP, 기존 Job-list Read Bridge
- 기존 Work: `JOBLIST-NRTX-20261112-001` (조회·실행 연결), `L1-WORKSPACE-RAG-20261111-001` (Viewer 연계)
- 기준: [Job-list·LLM·MCP 통합 E2E r0002](L1_JOBLIST_LLM_MCP_END_TO_END_IMPLEMENTATION_HANDOFF_r0002_20261130_KST.md)
- 상태: **실행 요청용 인계 / 현장 확인 및 수정·시험 NOT_RUN**. 본문 게시만으로 신규 Job·모델 호출·호스트 수정·외부 반출이 승인되지 않음.

## 0. Linux 로컬 Agent에 전달할 원샷 프롬프트

> 기존 Job-list 및 Linux MCP의 **Result/Evidence 원문 조회와 모바일 Agent 결과 회수**를 하나의 작업으로 조사하고, 실제 승인된 개발·시험 범위 안에서만 부족한 부분을 최소 보완·재시험해줘. 목적은 사용자가 장문의 MCP 응답을 타이핑하지 않아도 동일 Job/Run의 비민감 요약·문서 위치를 확인해 설계 피드백에 활용하는 것이야.
>
> **G0 — 기존 근거 우선, 읽기 전용 조사**
> 1. 실제 설치·활성·개발본의 버전, Git revision/dirty, 호출 identity/권한, MCP 도구 목록을 구분해. 현재 공개 ZIP을 Linux 활성본으로 단정하지 마.
> 2. 기존 `job_capabilities_read`, `job_catalog_read`, `job_queue_read`, `job_status_read`, `job_result_read`, Work/Evidence 조회 및 해당 Read Bridge의 **실제 파일·함수·입출력·ACL**을 찾아줘. 도구명이 다른 경우 실존 계약을 사용해.
> 3. 기존 Viewer G0 `JOB-20261128-VIEWER-AUTOUPDATE-G0-01`과 RACH 등 **기존 영수증**을 우선 대조해. Job → Run → Result/Report → Evidence → MCP 출력의 ID, 파일 실재, 해시/크기, 접근가능 여부를 확인하고, Queue DONE/Receipt만으로 Worker·LLM 성공을 선언하지 마. 소비 Job 재실행 금지.
> 4. `RESULT_UNSUPPORTED`를 원본 부재, Run ID 부재, Catalog/스키마/결과 유형 미등록, allowlist/ACL, 문서 분할·출력 제한으로 분류해 **최초 실패 단계**를 증거로 판정해. GitHub 401 등 접근 실패는 우회하지 말고 확인 가능한 로컬 근거만 이용해.
>
> **G1 — 실패 유형별 자동 대응**
> - **A. 기존 조회로 충분:** 변경 없이 REUSE. 실제 허용된 Result 본문 또는 문서 참조의 조회 방법과 반환 예시를 제시해.
> - **B. 원본은 있는데 조회 연결만 실패:** 기존 Catalog·Read Bridge·허용된 Result type 매핑을 확인해. 기존 계약으로 복구 가능한 결손은 승인된 **개발 checkout**에서만 최소 수정하고 단위·보안 회귀를 시행해. ACL 완화·전역 allowlist·임의 파일 경로 읽기 금지.
> - **C. 본문/분할 조회 미지원:** 기존 조회 인터페이스 확장부터 검토해. 개발본에 허용된 범위로만 bounded 페이지/커서, 총량·잘림 표시, 동일 snapshot·문서 ID, 권한 확인을 구현·격리시험해. 미확인 신규 API를 지어내지 마.
> - **D. Run/Worker/원본이 없거나 실행 불확실:** 기록된 상태를 UNKNOWN/NOT_RUN으로 구분하고 원인·재개 조건만 보고해. Job/LLM 재큐잉·재호출 금지.
> - **E. 승인·환경·권한 차단 또는 공유 경로 부재:** 해당 단계만 BLOCKED로 남기고 나머지 허용된 검증은 계속해. 외부 게시·권한 확대·운영 설치·재시작은 수행하지 마.
>
> **G2 — 같은 요청에서 시험·보완·판정**
> 1. 실제 변경 권한이 확인된 개발본에 한해 조사→최소 수정→단위·통합·ACL/경로이탈·교차 사용자 누출 방지·회귀→실패 원인 보완→재시험을 같은 범위에서 이어가. 운영본/DB/cron/Skill Updater/서비스/키는 변경하지 마.
> 2. 기존 결과로 가능한 읽기 시험과 **모바일 Agent의 실제 MCP readback**을 별도로 표시해. 모바일 Agent 호출 권한이 없으면 시뮬레이션을 PASS로 바꾸지 말고 `NOT_RUN` 및 검증 방법을 제시해.
> 3. 업무 원본 코드·제한 로그·비밀정보·상세 Evidence는 업무 환경에만 보존해. 설계 GPT가 접근할 공유 경로는 **이미 승인된 비민감 요약**만 확인하고, 신규 PUBLIC 게시·외부 전송은 별도 승인 없이는 하지 마.
>
> **최종 회신 — 왕복 질문 없이 한 번에**
> - 현재 상태: REUSE / CONNECT / PROVEN_GAP / UNKNOWN
> - 조사 대상: 설치/개발 revision, 실제 파일·함수, 원본 Result/Evidence 및 Job/Run 참조
> - 원인별 CASE, 실제 수정 diff·시험 PASS/FAIL/SKIP/NOT_RUN, 미검증/BLOCKED
> - 상세 원본은 기존 Work/Evidence에 연결하고 **비민감 요약 10줄 이내**로 결과·최초 실패·참조 ID·다음 한 동작 정리
> - 공유 가능한 근거 링크가 있으면 정확한 경로만 제시. 없으면 `NO_APPROVED_SHARE_PATH`로 표시해. **임의 GitHub 게시나 새 Job 생성으로 대체하지 마.**

## 1. 완료 판정·경계

- **LOCAL_PASS:** 동일한 기존 Job/Run에 귀속된 허용 문서의 본문 또는 페이지 조회, ID·ACL·내용 정합성, 관련 회귀시험을 실제 개발본에서 입증.
- **MCP_PASS:** 허용된 실제 Linux MCP 도구로 동일 Result/Evidence 참조 readback 확인. 모바일 Agent 미검증이면 `AGENT_READBACK=NOT_RUN`.
- **FEEDBACK_READY:** 원본의 업무 환경 보존과 별개로, 기존 승인된 공유 경로에서 비민감 요약을 설계 GPT가 직접 읽고 원본 참조·수정 revision을 대조할 수 있음. 공유 경로가 없으면 `NOT_READY`.
- **금지:** 새 모델 호출/유료 실행, 소비된 Job 재실행, 임의 권한 부여, LIVE/운영 전환, 승인 없는 반출. 기존 Work와 영수증 이력 보존.

## 2. 다음 한 행동

업무 Linux 로컬 Agent에게 §0 원샷 프롬프트를 **한 번만** 전달. 결과를 기존 Work/Evidence에 남기고, 실제 검증되지 않은 부분만 후속 Gate로 분리. Viewer 자체 개발은 기존 업무 GPT 경로를 유지.
