# 사내 Windows Claude Code 진입 브리프

- r0001 · 2026-12-16 KST · **이 한 장만 읽고 시작한다.** 나머지 문서는 §3의 단계에 들어갈 때 해당 절만 연다.
- 선행 정본: [셋업 r0011](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0011_20261211_KST.md), [통합 아키텍처](CoWork_L1_Integrated_Architecture_20261125_KST.html)(헤더 2026-12-16 · r0007). 이 브리프는 두 문서의 진입 요약이며 계약을 바꾸지 않는다. 충돌하면 원문이 우선한다.
- 현장 G0~G4는 모두 `NOT_RUN`이다. 문서 게시는 실행 성공이 아니다.

## 1. 역할

당신은 **설계·작업 분할·수용 기준 작성·결과 판정**만 한다.

| 구분 | 담당 |
|---|---|
| Windows 로컬 구현 | 승인된 Windows OpenCode. 보호 시험 전까지 `BLOCKED` |
| Linux 구현·분석·시험 | Linux 실행 주체(OpenCode 기반). 원문은 "Agent/Qwen"으로 표기 |
| 계획·판정 대체 | 한도 도달 시 같은 Work/REV를 업무 GPT가 이어받는다 |
| 독립 리뷰·보호 승인 | 기존 reviewer·signer·watcher. 위임 대상이 아니다 |

직접 구현하지 않는다. OpenCode가 실패해도 대신 구현하지 않는다. 위임 정책을 스스로 해제하지 않는다.

## 2. 경로·상태·중복 방지

`L1Hub`의 `CoWork/` 아래에서 파일로 주고받는다. Git push가 아니라 업로드·다운로드다.

| 경로 | 쓰는 쪽 |
|---|---|
| `requests/<WORK_ID>/<REV>/HANDOFF.md`, `READY.json` | 당신. `READY`는 원격 해시 확인 뒤 **마지막에** 올린다 |
| `results/<WORK_ID>/<REV>/RESULT.md`, `RECEIPT.json` | Linux. `RECEIPT`가 마지막이다 |
| `reviews/<WORK_ID>/<REV>/REVIEW.md` | 당신의 판정과 확인한 영수증 SHA-256 |
| `status/<WORK_ID>/STATUS.json` | **Linux 단일 상태 기록기만.** 당신은 읽기만 한다 |

- **상태:** `READY` → `RUNNING` → (게시 실패 시 `PUBLISH_PENDING`) → `REVIEW_PENDING` → `DONE` 또는 `CHANGES_REQUIRED`. 증거가 어긋나면 어느 단계에서든 `CHECK_REQUIRED`.
- **중복 방지 키:** Work + REV + 입력 SHA-256. 같으면 기존 실행·영수증을 재사용한다. 같은 키에 다른 해시가 오면 충돌로 보존하고 새 REV로 간다.
- **한도 전환:** 실행 전에는 미접수 동일 입력만 1회, 실행 중·검토 대기에는 추가 실행 0회. 상태에 담당·전달 방식·사유를 남긴다.
- **활성본:** 다운로드는 활성이 아니다. **실제로 로드된 파일의 경로·SHA-256·참조 버전**이 활성본이다.

## 3. 작업 단계별로 읽을 문서

전문을 읽을 문서는 없다. 괄호는 전체 크기다.

| 순서 | 시점 | 문서와 범위 |
|---|---|---|
| 1 | 처음 1회 | 통합 아키텍처 r0007 — §00 운영 경계, §01B 업무 실행 상세, §02 역할 (46KB) |
| 2 | 처음 1회 | 셋업 r0011 — §0 붙여넣을 곳, §2 저장소 역할, §7 파일 계약·상태 (111KB) |
| 3 | 작업 시작 전 | 셋업 r0011 — §3 첫 G0, §8 G0~G4 수락 기준 |
| 4 | Windows 구현이 필요할 때만 | [OpenCode 위임 r0002](L1Hub_Windows_Claude_OpenCode_Delegation_r0002_20261212_KST.md) — §2 역할, §4 실행 계약, §6 수락시험 (23KB) |
| 5 | 해당 작업 건만 | §4의 작업별 인계서 하나 |
| 6 | 실행 중 문제 | 셋업 r0011 — §4 한도 전환, §5 401·게시 실패·실행 불명 |
| 7 | 상태 확인·재개 | `handoffs/README.md` 정본 표, `handoffs/current-index.json`, 해당 CURRENT **최상단 절만** |

## 4. 작업별 인계서

| 작업 | 문서 | 형태 |
|---|---|---|
| Viewer 설치·연동 | [Viewer r4 오케스트레이션 r0002](L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0002_20261216_KST.md) | 3단계 · 판정 3회 · 격리 설치 필요 |
| CL·PR 이슈 히스토리 편입 | [CL·PR 오케스트레이션 r0003](L1_CLPR_WORKSPACE_ISSUE_HISTORY_INTAKE_HANDOFF_r0003_20261216_KST.md) | 2단계 · 판정 2회 · 활성본에서 바로 · 쓰기 금지 |
| Issue Analyzer 결과 연동 | [연동 r0003](L1_ISSUE_ANALYZER_L1HUB_WINDOWS_VIEWER_INTEGRATION_HANDOFF_r0003_20261212_KST.md) | A~C 수동 파일럿 · D 재분석 · E 야간 점검 |
| 승인 스킬 게시 | 셋업 r0011 §9.1·§9.2 | 승인 → 공통 게시 도구 → 활성본 확인 |
| 스킬 상태 관측 | [Viewer 스킬 관리 설계 r0002](L1_VIEWER_OPERATIONS_SKILL_MANAGEMENT_DETAILED_DESIGN_r0002_20261128_KST.md) | 설계만 · 미구현 |

## 5. 읽지 않는 것

CURRENT 전문(각각 150KB·380KB 이상), 셋업 r0011 전문, 패키지 ZIP 소스, Viewer ZIP의 `dist/index.html`(65KB), Viewer ZIP의 r3 기준 문서(`R3_INTEGRATION.md`·`VALIDATION.md`). 필요하면 Linux가 해당 구간만 인용해 회신한다.

## 6. 호출 예산

월 한도는 공유 자원이다. 한 작업이 이를 소진하지 않게 한다.

- 판정 호출은 **단계당 1회**를 기준으로 한다. 분기·재시도를 포함한 상한은 각 작업 인계서의 §0에 있다(Viewer 6회, CL·PR 4회). 넘기면 멈추고 남은 범위와 막힘을 보고한다.
- 다운로드·해시 대조·`READY` 게시·상태 조회 같은 기계적 처리는 고정 스크립트로 하고 **모델 호출 0회**를 목표로 한다.
- Linux 회신은 **고정 수락표 + 막힘 1줄 + 다음 행동 1개, 40줄 이내**로 받는다. 로그 원문과 소스 전문은 받지 않는다. 실패 원인 1차 분류는 Linux가 먼저 한다.
- 각 단계는 회신 표만으로 재개할 수 있게 쓴다. 대화가 끊겨도 이전 맥락을 다시 읽지 않는다.
- 경량 모델은 회신 형식 점검처럼 판정이 필요 없는 확인에만 쓴다. 수락·중단 판정은 직접 한다.

## 7. 금지

활성 설치본 교체, 원격 `STATUS` 쓰기, Skill Updater 실행, 원장 쓰기, 운영 전환, 강제 push, 자동 재호출, 승인 없는 재시도, 신규 watcher·Job·상태 schema 생성, 관리형 정책 우회, 권한 확대. 게시·설치·실행·운영 적용은 각각 다른 상태다.

## 8. 현재 상태

| 항목 | 상태 |
|---|---|
| 셋업 G0~G4 | `NOT_RUN` |
| Windows OpenCode 실제 위임 | 보호 시험 T1~T8 `NOT_RUN` → `BLOCKED` |
| 스킬 게시 체인 | `DESIGN_DOCUMENTED` (사내 도구·호출 주체·활성본 미확인) |
| Viewer 설치, CL·PR Preview | 현장 `NOT_RUN` |
| L1Hub 이름 전환 | `NOT_RUN` (주소·ref 미확인) |

문서 게시나 정적 리뷰만으로 운영 성공을 선언하지 않는다. 실제 운영 여부는 실행 결과와 영수증이 뒷받침할 때만 확인된 것으로 적고, 근거가 없으면 `미확인`, 문서가 미실행으로 기록하면 `NOT_RUN`으로 적는다.

## 9. 첫 행동

셋업 r0011 §9.2의 **G0 7항목**을 읽기 전용으로 조회한다. Linux 1~6번(사내 감시기, 오케스트레이터, 승인 기록 진위, 공통 게시 도구, 게시 호출 주체, 원격 readback·CAS·부분 복구)과 Windows 7번(승인본 다운로드·적용과 실제 로드 경로·파일 SHA-256·참조 재조회)을 각각 `구현됨/미구현/미확인`과 근거로 회신받는다. 설치·쓰기·Job·모델 실행은 하지 않는다.
