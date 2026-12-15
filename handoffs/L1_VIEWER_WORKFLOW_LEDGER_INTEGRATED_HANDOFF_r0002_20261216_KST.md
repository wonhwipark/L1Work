# Viewer r4 · Workflow 1.6.77 · Ledger 0.7.48 — Linux 설치 오케스트레이션 인계

- r0002 · 2026-12-16 KST · [r0001](L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0001_20261215_KST.md)을 대체한다. r0001은 패키지 출처 기록으로 보존한다.
- 오케스트레이터는 **사내 Windows Claude Code**다. 실제 설치·연결·시험은 **Linux LLM**이 수행한다. Windows 로컬 코드 수정이 필요하면 OpenCode 위임 경로를 쓴다(준비 중, §6).
- 목적: 최소 토큰으로 Linux 별도 사본에 설치·연결·검증까지 **왕복 3회**로 끝낸다. 현장 설치·인증 연동·운영 전환은 `NOT_RUN`이다.
- 기준 저장소는 GitHub PUBLIC `wonhwipark/L1Work`, 기준 브랜치 `main`, 표준 배포 참조는 아래 세 Release 자산이다.

## 0. 오케스트레이터가 읽을 전부

이 절만 읽고 시작한다. 나머지 절은 해당 단계에 들어갈 때만 연다.

| 패키지 | 파일 | SHA-256 | 압축 내부 |
|---|---|---|---|
| Viewer r4 | `L1_Viewer_060_r4_Review.zip` | `436d1d89552ea1103854e235beac2cacf076ca44fddd0b75975b5637c9a8e481` | `dist/`, `integration/`, `INTEGRATION.md` |
| Workflow 1.6.77 | `l1-fix-workflow_v1_6_77_1215.zip` | `d20b6406675fde5c101521b8748796ad86cc2cd64031e489e0b84160ccf7db31` | `l1-fix-workflow/` 하위에 스킬 루트 |
| Ledger 0.7.48 | `work-ledger-kernel_v0_7_48_1215.zip` | `fd644dcafa9cfc0a5e75794eff6d8c2c3efe2bd9a5afd32e97ec08ffe8bd0ca8` | 루트에 `SKILL.md`와 `work_ledger_kernel/` |

세 자산은 [Viewer r4 Release](https://github.com/wonhwipark/L1Work/releases/tag/l1-viewer-v0.6.0-preview.4)와 [Workflow·Ledger Release](https://github.com/wonhwipark/L1Work/releases/tag/l1-workflow-v1.6.77-ledger-v0.7.48-preview.1)에 있다. 세 패키지 모두 `development_not_for_deployment`이며 활성 설치본을 교체하지 않는다.

**단계:** P1 읽기 전용 G0 → P2 별도 사본 설치·연결 → P3 검증·판정. 각 단계는 Linux 왕복 1회다.

**반드시 지킬 것 세 가지.**

1. **버전 사전 점검(A1)을 통과하기 전에는 API를 연결하지 않는다.** 활성본 Workflow 1.6.74 또는 1.6.76에는 `l1_fix_workflow.viewer_bridge`가 없고, Ledger 0.7.42·0.7.47에는 `work_read_revision`이 없다. 연결하면 목록은 보이고 **상세만 전부 503**이 되어 서비스 장애와 구분되지 않는다.
2. **권한 콜백 2개는 새로 구현한다.** `existing_inventory_access()`와 `existing_work_access(work_id)`는 "연결"이 아니라 사내 인증 서비스 기준으로 작성할 코드다. 파일럿 Work는 **Worker/Job 실행 기록(run_id)이 있는 건**으로 고른다. run_id가 없으면 상세가 항상 `unbound`다.
3. **활성본과 별도 사본을 분리한다.** 설치는 격리 경로에만 하고, 기존 Viewer 입구·설정·가독성 변경·쓰기 권한을 건드리지 않는다. 시험 전후 원장 파일 해시가 같아야 한다.

**읽지 않는 것:** `dist/index.html`(약 65KB), 세 ZIP의 소스 코드, `R3_INTEGRATION.md`와 `VALIDATION.md`(r3 기준 문서), 셋업 r0011 본문. 필요하면 Linux가 해당 구간만 인용해 회신한다.

**중단 규칙:** A1 실패, 원장 쓰기 감지, 활성본 변경 감지, 인증·권한 거부 중 하나가 나오면 즉시 중단하고 §7로 복귀한다. 재시도는 REV당 1회, 자동 재호출 0회다.

## 1. 역할과 토큰 규칙

| 주체 | 하는 일 |
|---|---|
| 사내 Windows Claude Code | 이 인계서의 범위 확정, HANDOFF·READY 작성, 회신 판정, 다음 단계 결정 |
| Linux LLM | 다운로드·해시 대조·압축 해제·A1 점검·콜백 구현·연결·시험 실행·원인 1차 분류 |
| Windows OpenCode | Windows 로컬 코드·스크립트 수정이 필요할 때만(§6) |
| 사용자 | 요청·회신 전달, 운영 전환 판정 |

**호출 상한(이 작업 전체).** 오케스트레이터의 판정 호출은 단계당 1회, 합계 **3회**를 기준으로 한다. 분기·재시도를 포함해 **6회**를 넘기면 진행을 멈추고 남은 범위와 막힘을 사용자에게 보고한다. 월 한도가 공유 자원이므로 이 작업이 한도를 소진하지 않게 한다.

| 단계 | 오케스트레이터 호출 | 비고 |
|---|---|---|
| P1 판정 | 1 | 회신 5항목만 읽는다 |
| P2 판정 | 1 | A1 상세값과 1~6 결과만 읽는다 |
| P3 판정 | 1 | 수락표 A1~A9만 읽는다 |
| 분기·재시도 | 최대 3 | §5 표로 블록을 고르므로 추가 분석 호출을 만들지 않는다 |

- 기계적 처리(다운로드, 해시, 상태 조회, 파일 배치)는 고정 스크립트로 하고 **모델 호출 0회**를 목표로 한다.
- 회신 형식 점검처럼 판정이 필요 없는 확인은 경량 모델에 맡기고, 수락·중단 판정은 오케스트레이터가 한다.
- 각 단계는 회신 표만으로 재개할 수 있게 쓴다. 대화가 끊겨도 이전 맥락을 다시 읽지 않는다.
- Linux 회신은 **고정 수락표 + 막힘 1줄 + 다음 행동 1개, 40줄 이내**로 받는다. 로그 원문·소스 전문은 받지 않는다.
- 실패 원인 1차 분류(버전 / 권한 / 원장 / 성능)는 Linux가 먼저 한다. 오케스트레이터는 분류와 §5 분기표로 다음 블록을 고른다.
- P1에서 막히면 P2를 보내지 않는다. 이것이 가장 큰 절약이다.

## 2. P1 — 읽기 전용 G0

```text
[P1 G0 · 읽기 전용] 아래만 조회해 주세요. 설치·쓰기·서비스 변경은 하지 않습니다.
1. 활성 Viewer의 입구 경로와 기존 인증 서비스의 라우트 추가 지점, 로그아웃·권한 갱신 통지 지점.
2. 활성 Workflow와 Ledger의 버전·설치 경로. 별도 사본을 둘 격리 경로와 python3 버전.
3. skill-updater 설정의 mode와 allow_root_zip_discovery 값. 자동 갱신이 활성본이나 격리 경로를 바꾸는지.
4. 사용자별 허용 Work ID의 출처(ACL 유무). 허용 필드로 쓸 수 있는 값(title, state, jira, updated_at).
5. Worker 또는 Job 실행 기록으로 run_id가 확인되는 Work 1건의 ID와 그 귀속 근거.
회신: 항목별 CONFIRMED·UNKNOWN·BLOCKED + 근거 1줄, 막힘 1줄, 다음 행동 1개. 40줄 이내.
```

3번이 `mode=auto`이고 `allow_root_zip_discovery=true`이면 보고만 하고 설정을 바꾸지 않는다. 자동 갱신이 활성 Workflow·Ledger를 저장소 루트의 개발 ZIP으로 올릴 수 있으므로, P3의 A6에서 시험 전후 활성본 버전을 함께 기록한다. 설정 변경은 별도 승인이다.

4번 또는 5번이 UNKNOWN이면 P2를 보내지 않는다. 콜백을 채울 수 없고 상세가 검증되지 않는다.

## 3. P2 — 별도 사본 설치와 연결

```text
[P2 설치·연결] P1에서 확인한 격리 경로에서만 진행해 주세요. 활성본은 건드리지 않습니다.
1. 세 ZIP을 Release에서 받아 SHA-256을 인계서 값과 대조하고, 각각 별도 폴더에 풉니다.
2. PYTHONPATH에 Ledger 루트, Workflow의 l1-fix-workflow, Viewer r4의 integration을 지정합니다.
3. 버전 사전 점검(A1)을 먼저 실행합니다. Ledger VERSION=0.7.48, Workflow 버전=1.6.77,
   `import l1_fix_workflow.viewer_bridge` 성공, kernel에 work_read_revision 존재.
   하나라도 실패하면 연결하지 말고 실패 항목만 회신해 주세요.
4. A1 통과 후에만 기존 인증 서비스의 별도 사본에 dist/index.html을 배치하고,
   GET api/works와 api/detail을 integration/workspace_api.py의 dispatch에 연결합니다.
   두 경로는 index.html이 놓인 디렉터리 기준 상대 경로입니다. 화면을 /<경로>/index.html로 제공하면
   API도 /<경로>/api/works와 /<경로>/api/detail이어야 합니다.
   인증 실패는 401 또는 403으로 응답해야 합니다. 로그인 화면으로 리다이렉트하거나 HTML을 반환하면
   클라이언트가 요청을 버리고 조회 불가로만 표시합니다. 응답 Content-Type은 application/json입니다.
   두 경로에 같은 기존 인증·권한 검사를 적용하고 교차 출처 허용 헤더를 추가하지 않습니다.
5. 권한 콜백 2개를 P1의 ACL 근거로 구현합니다. 인벤토리는 allowed·scope·work_ids·fields와
   완전성을 독립 확인했을 때만 complete=true. 상세는 scope·work_id·allowed·revision·run_id와
   서버가 대조한 event_ids·evidence_ids·검증된 receipt만 채웁니다. 브라우저 입력을 신뢰하지 않습니다.
6. 로컬 화면 확인이 필요하면 dist/demo.html을 엽니다. 실데이터는 dist/index.html만 사용합니다.
회신: 1~6 각 PASS/FAIL + 근거 1줄, A1 상세값, 막힘 1줄, 다음 행동 1개. 40줄 이내.
```

`read_for_viewer`는 내부에서 `kernel.viewer_reader()`를 쓴다. 기존에 `read_work`를 직접 호출하던 연결부만 교체하고 새 엔드포인트를 만들지 않는다. 상세 응답은 `read_work` 결과만 전달하고 Kernel 객체·진단 응답·개인 메모·ACL 원문은 브라우저로 내보내지 않는다.

## 4. P3 — 검증 수락표

```text
[P3 검증] 아래 수락표를 그대로 채워 주세요. 실패 항목은 §5 분류(버전·권한·원장·성능) 중 하나를 붙입니다.
```

| ID | 확인 | PASS 기준 |
|---|---|---|
| A1 | 버전 사전 점검 | 0.7.48·1.6.77, `viewer_bridge` import, `work_read_revision` 존재 |
| A2 | 목록 페이지와 검색 복귀 | 201번째 Work까지 이동 후 목록 복귀 시 현재 검색어·페이지 유지 |
| A3 | Work 1건 대조 | 원장·Workflow·Viewer의 최신 근거와 이력이 일치. 상세 status=ok, identity의 work_id·revision·run_id 일치 |
| A4 | 경계 응답 | 다른 권한 사용자 403, 부분 조회 `partial`·total=null, 조회 실패 503, 정상 0건 `ok`·total=0 |
| A5 | 손상·불일치 | 근거 파일 손상과 버전 불일치에서 상세를 보류하고 최신 검증·영수증 판정을 내리지 않음 |
| A6 | 쓰기 0 | 시험 전후 원장 파일 해시 동일. 활성 Viewer·Workflow·Ledger 버전 전후 동일 |
| A7 | 권한 변경 | 사용자·권한 변경 시 `window.L1Workspace.clear()` 호출 또는 확인된 대체 동작. 늦게 도착한 응답이 새 화면에 쓰이지 않음 |
| A8 | 응답 시간과 경합 | 목록 첫 페이지·상세 각 측정값, 409 발생 횟수, 2쪽 이동 성공 여부 |
| A9 | 메뉴 경계 | Knowledge·Recovery·Source Map·MSC·운영 관리는 기존 경로 그대로이며 r4 사본이 가로채지 않음 |

A8은 측정값을 반드시 숫자로 받는다. 목록 요청마다 원장을 최대 1만 건 읽고, 목록 개정값에 화면 필드가 들어가므로 원장이 자주 바뀌면 2쪽 이후 요청이 409로 첫 페이지로 돌아갈 수 있다. 409가 반복되면 성능·경합 분류로 보고하고 운영 전환을 보류한다.

Workflow 전체 시험에는 기존 실패 34건이 남아 있다. r3의 구형 시험 `test_workflow_limit_and_recovery`는 1.6.76에서 51번째 근거가 누락되는 것을 기대하므로 1.6.77에서는 반대로 실패한다. 이 한 건은 알려진 역전이며 신규 연결 시험이 해당 근거의 표시를 확인한다. 나머지 실패가 조회 경로에 걸리는지는 별도 분류 항목이다.

## 5. 실패 분기

판정 호출을 늘리지 않도록, 아래 표로 다음 블록을 바로 고른다.

| 관측 | 분류 | 다음 행동 |
|---|---|---|
| 상세가 전부 503 | 버전 | A1 재점검. `viewer_bridge`와 `work_read_revision`부터 확인 |
| 상세가 `unbound` | 권한 | run_id가 확인되는 다른 Work로 교체. 콜백의 revision·run_id 확인 |
| 목록이 비거나 403 | 권한 | 콜백의 work_ids·fields·scope 값 확인. fields는 허용 4종만 |
| 목록·상세가 모두 조회 불가로만 표시 | 버전 | 경로 또는 응답 형태 문제. API 상대 경로, 리다이렉트 없음, JSON Content-Type을 차례로 확인 |
| 상세가 `denied`인데 권한은 있음 | 권한 | 요청 scope와 인벤토리 scope 불일치. 같은 요청에서 두 값 비교 |
| 2쪽 이동이 계속 409 | 성능 | 목록 개정값 변동. A8 측정값과 함께 보고하고 전환 보류 |
| 활성본 버전이 바뀜 | 원장 | 즉시 중단. skill-updater 자동 갱신 여부를 P1 3번 값과 대조 |
| 원장 파일 해시 변동 | 원장 | 즉시 중단하고 §7 복귀. 원장 복원·이행은 하지 않음 |

## 6. Windows 측 작업과 OpenCode 위임

이번 설치에 Windows 로컬 코드 변경은 필요하지 않다. 오케스트레이터는 문서와 요청문만 쓴다.

- 조회용 스크립트 등 Windows 로컬 코드가 필요해지면 Sonnet이 직접 구현하지 않고 [OpenCode 실행 위임 r0002](L1Hub_Windows_Claude_OpenCode_Delegation_r0002_20261212_KST.md)의 경로를 쓴다. 같은 문서의 보호 시험 T1~T8은 `NOT_RUN`이므로 실제 위임은 `BLOCKED`로 유지한다.
- 따라서 Windows 코드 변경이 필요하면 범위와 수락 기준만 적어 사용자에게 보고하고, 보호 시험을 먼저 진행할지 판단받는다. 보호 근거 없이 대신 구현하지 않는다.
- Linux 실행 주체도 OpenCode 계열이면 같은 문서의 권한·비대화형 승인·프로세스 트리 기준을 Linux에도 적용해 P1에서 확인한다. 해당 항목은 셋업 인계서의 후속 개정 대상이다.

## 7. 복귀

1. 연결한 사본에서 두 API 경로와 `dist/index.html` 배치를 제거한다.
2. 기존 Viewer 입구·설정·가독성 변경·딥링크·쓰기 권한이 그대로인지 확인한다.
3. 활성 Workflow·Ledger 버전과 원장 파일 해시를 다시 확인한다.
4. 원장 복원이나 데이터 이행은 하지 않는다. 실패 단계와 마지막 성공 근거만 남긴다.

## 8. 고정 근거와 미검증

- 세 ZIP의 SHA-256은 각 Release 노트 값과 일치함을 확인했다. 패키지 내부 적용 절차는 Viewer r4의 `INTEGRATION.md`, 두 스킬의 `docs/VIEWER_READ_1215.md`에 있다.
- 정식 Release `public-skills-20261212-updater-v0.5.45`의 안정판은 Workflow 1.6.74·Ledger 0.7.42다. 이 조합에는 r4가 쓰는 두 진입점이 없다(§0의 1번).
- r4는 Work 목록·상세만 연결한다. Knowledge, Recovery, Source Map, MSC, 운영 관리의 실데이터는 기존 경로에서 계속 확인한다.
- 미검증: 실제 Linux 인증 연동, 실데이터, 응답 시간, 동시 접속 경합, 기존 활성본과의 통합, 독립 리뷰, 운영 전환. 이 인계서는 설계·오케스트레이션 계약이며 설치 성공 기록이 아니다.
- 이 문서 게시는 watcher·Job·업무 호스트 실행 트리거가 아니다.
