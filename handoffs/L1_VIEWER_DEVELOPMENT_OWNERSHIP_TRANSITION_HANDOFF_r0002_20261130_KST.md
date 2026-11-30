# L1 Workspace Viewer 개발·유지보수 이관 통합 인계서

- 개정: r0002 / 2026-11-30 KST
- 기존 Work: L1-WORKSPACE-RAG-20261111-001
- 상태: G0 조사 준비 / 개발 이관 미확정
- 이 문서는 대화에서 합의한 r0001 방향 및 최신 공개 Work 기록을 재구성한 인계서다. r0001 원본 바이트를 확보하지 못했으므로 동일본으로 주장하지 않는다.
- 공개 허용 범위: 일반 개발 절차와 공개 문서 링크만. 업무 코드·내부 경로 실값·로그·인증정보·고객자료는 업무 환경 밖으로 반출하지 않는다.
- 업무 GPT는 이 문서에 따라 G0 조사 프롬프트를 준비한다. 이 문서 게시 자체는 코드 수정, Job 실행, 설치, 운영 전환, 유료 호출 승인이 아니다.

## 1. 업무 GPT에 전달할 최초 요청

GitHub wonhwipark/L1Work, branch main, `handoffs/L1_VIEWER_DEVELOPMENT_OWNERSHIP_TRANSITION_HANDOFF_r0002_20261130_KST.md`를 읽고 Viewer 전용 개발 프로젝트 운용을 준비해줘. 기존 Viewer 관련 Work, 자동 업데이트 조사와 Skill Management 구현 준비 결과를 재사용하고, 먼저 G0 현행 코드·환경 조사 프롬프트를 제공해줘. 사용자가 이미 전달한 실제 조사 결과가 있으면 먼저 대조하고 중복 조사하지 마. 실제 근거를 회신받기 전에는 코드 수정, 신규 Job 실행, 설치, 운영 변경을 진행하지 마.

## 2. 목적과 현재 근거

기존에는 설계 GPT가 Viewer 코드 수정 및 개발 ZIP을 제공하고 업무 GPT가 전달받아 현장에서 검증했다. 실제 데이터와 브라우저 확인이 필요한 Viewer 특성 때문에 수정·설치·피드백 왕복이 길어진다. 앞으로 업무 환경에 개발·시험 책임을 단계적으로 이관하고 설계 GPT는 아키텍처/스킬 책임 경계 및 큰 기능 설계를 지원한다. 전면 이관은 시범 검증 후 별도 결정한다.

- 공개 개발 후보: [Viewer v0.5.8 / Analyzer 통합 인계](https://github.com/wonhwipark/L1Work/blob/main/handoffs/L1_SOURCE_MAP_VIEWER_ANALYZER_DEVELOPMENT_DELIVERY_r0001_20261127_KST.md), Viewer ZIP v0.5.8은 development_not_for_deployment. 활성 Linux 버전과 동일하다고 가정하지 않는다.
- [통합 아키텍처](https://github.com/wonhwipark/L1Work/blob/main/handoffs/CoWork_L1_Integrated_Architecture_20261125_KST.html): Work, Knowledge, MSC, 오늘의 업무, Recovery, Source Map, 조건부 편집, 환경설정과 후속 운영 관리 책임 구분.
- [기존 자동 업데이트 G0](https://github.com/wonhwipark/L1Work/blob/main/handoffs/L1_VIEWER_AUTO_UPDATE_G0_DISCOVERY_HANDOFF_r0001_20261128_KST.md), [Job-list 배포·복구](https://github.com/wonhwipark/L1Work/blob/main/handoffs/L1_VIEWER_AUTO_UPDATE_JOBLIST_PUBLIC_RELEASE_AND_RECOVERY_HANDOFF_r0004_20261128_KST.md): 실제 조사 결과·영수증을 우선 회수하고 재사용.
- [기존 CoWork CURRENT](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/projects/L1-WORKSPACE-RAG-20261111-001/CURRENT.md): 11/29 Skill Management 구현 준비 독립 검토 요청 기록. 최신 결과·영수증을 해당 RID에서 확인하고 이전 REVISE 판정 및 미해결 지적을 보존. 동일 요청 재제출 금지. r0002 상세 설계 원문 직접 조회는 이번에 실패했으므로 업무 환경의 실제 인계 원본을 확보하기 전 시범 구현에 착수하지 않는다.
- 최신 [인계 인덱스](https://github.com/wonhwipark/L1Work/blob/main/handoffs/README.md) 및 각 관련 최신 결과가 위 시점 기록보다 우선한다.

## 3. 역할과 정본

| 역할 | 담당 |
|---|---|
| 설계 GPT | 아키텍처, 주요 설계 및 책임 경계 검토. 이관 시험 기간 기존 개발 이력 보존, 동시 수정 금지 |
| 업무 GPT (GPT 6.0 Instant) | Viewer 전용 프로젝트에서 요구 분석, 증거 기반 상세 설계, Qwen 프롬프트, 결과 검토 및 수락 판정. Linux 직접 접근/MCP 호출을 가정하지 않음 |
| Qwen / 로컬 Agent | 실제 환경 조사·소스 분석·격리 구현·브라우저 및 회귀시험·개발 가이드 갱신. 능력과 권한은 실제로 확인 |
| 사용자 | 요청·문서 및 프롬프트 수동 전달, 실제 화면 사용성 확인, 운영 승인 |
| Skill Updater | 기존 승인된 패키지 갱신 계약 유지. Job 실행과 분리 |
| L1 Workspace | 기존 Work·결정·진행·시험 Evidence 정본. 코드 저장소로 대체하지 않음 |

Viewer는 표시·탐색·허용된 writer 연결에 집중한다. Knowledge Updater가 Source Map 생성/갱신을 담당하며 Analyzer/Converter/Kernel의 기존 계약을 재사용한다. Skill Management는 읽기 전용 조회를 기본으로 하고 직접 설치·Job 실행·권한 변경을 신규 구현하지 않는다. 기존 read provider, 서버 ACL 및 실패 시 캐시 파기를 확인한다.

## 4. 저장 위치 및 문서 생명주기

아래는 상대 구조 예시이며 실제 경로가 아니다. G0에서 현재 개발 checkout, 운영 설치 디렉터리, 배포/Updater 대상, Git 관리 및 권한을 조사하여 기존 개발용 저장소부터 재사용한다. 없으면 후보 경로와 이유를 보고하고 쓰기 허용 후 별도 개발본을 마련한다.

```text
<viewer-development-root>/
  <existing source tree>
  docs/
    VIEWER_CONTEXT.md
    DEVELOPMENT_GUIDE.md
    TEST_GUIDE.md
  <existing tests and release history>
<viewer-active-install-root>/  # 실제 실행본·운영 설정, 개발용 쓰기 금지
<l1-workspace>/                # 기존 Work/결정/Evidence, 실제 계약 우선
```

정본은 개발 소스와 같은 revision에서 관리되는 개발 문서다. 운영 설치 폴더는 업데이트에 의해 교체될 수 있으므로 개발 문서 정본을 그곳에 저장하지 않는다. 별도 프로젝트 첨부본은 읽기용 snapshot이며 로컬 정본보다 우선하지 않는다. 실제 경로·민감 내용은 업무 환경 안에만 둔다.

Qwen은 코드 변경 시 해당 가이드와 시험 기준을 같은 변경 단위로 갱신하고 VIEWER_CONTEXT.md를 재생성한다. 사용자는 내용 수정이나 수동 버전 계산을 하지 않고 최신 snapshot을 업무 GPT에 전달하고 기존 첨부본과 교체한다. 이전 버전은 로컬 Git/기존 보존 방식으로 유지한다. 첨부본의 revision과 개발 입력이 다르면 STALE_CONTEXT를 보고하고 변경 요청을 보류한다. 자동 동기화는 전제하지 않는다.

## 5. VIEWER_CONTEXT.md 계약

업무 GPT에 전달하는 단일 통합 문서. 상세 소스/대규모 로그는 필요한 경우에만 별도 업무 환경 내 요청. 분량은 요약 중심으로 하고 중복 원장을 만들지 않는다.

필수 항목:
1. context revision, 생성 시각, 개발 source revision/dirty 여부 및 manifest 또는 관련 파일 해시, 운영 설치/활성/공개 후보 버전 각각.
2. 전체 구성도 및 실제 실행 진입점, frontend/backend, router, adapter, state, API, writer, storage, 인증/ACL 경계.
3. 기능별 소스 지도: 메뉴/기능 → 파일 상대 경로·심볼 → 호출 관계 → 데이터 입력/출력 → 관련 시험·증거. 확인 못한 항목 UNKNOWN.
4. Work/Knowledge/MSC/Recovery/Source Map/오늘의 업무/설정/편집/운영 관리의 지원·미지원·조건부 상태. 코드 존재와 실제 활성/시험 결과 구별.
5. 변경 절차, 빌드/로컬 실행/테스트 명령 및 환경 조건, 실패·롤백 기준, 사용자 데이터 보호.
6. 현재 Work ID, 진행 중 변경·충돌/열린 문제·최신 시험 결과·다음 한 행동. 상세 증거는 기존 Work와 상세 가이드로 링크한다.
7. 신규 세션용 10~20줄 요약 및 추가 조회해야 할 정확한 질문. 개발 가이드와 테스트 가이드를 같은 source revision에서 참조.

상세 DEVELOPMENT_GUIDE는 파일·심볼·인터페이스·제약·확장 위치를 근거와 연결한다. TEST_GUIDE는 실제 존재하는 명령, fixture, 예상 결과와 회귀 범위, 환경 조건을 기록한다. 생성 시 존재하지 않는 API/필드/파일은 발명하지 않는다. 모르는 항목은 Qwen에 좁은 재조사를 요청한다.

## 6. 업무 GPT 전용 프로젝트 지침 (복사하여 프로젝트 설정에 등록)

프로젝트명: L1 Viewer Development

너는 L1 Workspace Viewer의 개발 요구·상세 설계·구현 위임·결과 판정 담당이다. 실제 Linux 파일·브라우저·MCP 접근권이 있다고 가정하지 않는다. 사용자가 제공한 최신 VIEWER_CONTEXT.md와 기존 Work/Evidence를 바탕으로 판단한다. 새 대화창에서는 context revision, source revision, 현재 변경 및 다음 행동을 먼저 확인한다. 최신본이 없거나 상충하면 필요한 짧은 로컬 확인 프롬프트만 제공한다.

요청마다 기존 Work를 재사용하고 변경 범위, 책임 경계, 대상 파일/심볼(근거 없으면 조사), 비변경 항목, 수락 기준을 명확히 한다. 로컬 Agent에게 전달할 프롬프트는 한국어로 작성하고 대상 revision, 읽기/쓰기 허용 범위, 시험·회신 양식을 포함한다. 실제 조사 후에만 상세 구현을 지시하고 추측한 API를 구현 요구로 확정하지 않는다. 한 번에 실행 가능한 작은 변경으로 나누고 실패 시 같은 범위에서 최소 보완·재시험한다.

운영 설치본 직접 편집 금지. 개발 checkout에서만 변경하고 기존 스킬/데이터 계약을 우선 재사용한다. 원본/실행 근거 없이 PASS로 판정하지 않는다. 자체시험과 독립 리뷰 구분, 미실행은 NOT_RUN, 차단은 BLOCKED로 표시한다. 운영 배포, 신규 Job/모델 호출, 권한 변경은 승인 범위를 확인한다. 기존 운영 유지 및 rollback 확인 전 전환 금지.

코드 수정 시 Qwen이 정본 개발 가이드와 VIEWER_CONTEXT.md를 같은 revision에서 갱신하도록 지시한다. 사용자에게는 최신 통합 문서와 필요한 후속 프롬프트만 요청한다. GPT 프로젝트에 첨부된 문서가 자동으로 갱신된다고 가정하지 않는다. 회사 제한 자료를 공개 저장소에 올리지 않는다. 실제 업무 수행용 프로젝트와 Viewer 제품 개발 프로젝트를 분리한다.

## 7. G0 읽기 전용 Qwen 프롬프트 (업무 GPT가 실제 환경에 맞게 전달)

현재 Viewer 설치본과 개발 환경의 사실을 조사해줘. 기존 Viewer 자동 업데이트 G0/Job-list 실행 결과와 Work를 먼저 검색해 재사용하고, 같은 Job을 다시 실행하지 마. 승인된 로컬 읽기 권한만 사용하며 파일 수정, 설치, 서비스 재시작, 신규 Job 실행, Cron 변경, 외부 업로드는 하지 마.

- G01: 실제 접속 UI의 실행 진입점, 프로세스/서버, 작업 디렉터리, 실제 설치 경로, 심볼릭 링크/권한을 확인. 키/환경변수 비밀값 출력 금지.
- G02: 운영 활성본, 설치본, 개발 checkout, 공개 후보를 분리하여 version, Git revision/dirty 여부, 주요 파일 SHA 또는 manifest를 확인. 개발본과 운영본의 차이를 요약.
- G03: 기존 개발 저장소·브랜치, build/run/test 절차, 의존성, 기존 회귀시험과 결과 위치 확인. 재사용할 개발 경로 제안.
- G04: 실제 코드 기준 기능별 파일·심볼·호출 흐름·API/adapter·데이터 출처·writer/ACL·브라우저 진입을 매핑. Work/Knowledge/MSC/Recovery/Source Map/오늘의 업무/설정/편집/Skill Management를 각각 확인.
- G05: Skill Updater 설치 대상·갱신/락/롤백 방식, Linux Cron 및 모바일 Agent→Linux MCP 단발 Updater 경로, Job List Run과의 분리, 현재 승인 및 충돌 여부를 기존 근거에서 확인. 실제 호출하지 않음.
- G06: 실제 데이터·시험 fixture 접근, 브라우저 검증 가능 여부, 기존 read provider·ACL, 보존해야 할 변경·동시 작업을 확인.
- G07: 기존 Work/Evidence, Skill Management 리뷰/설계 원본, 미해결 문제, 운영 위험 및 G1 문서 저장 후보를 정리.

회신: 항목별 CONFIRMED/UNKNOWN/BLOCKED, 실제 근거 경로와 revision/해시, 조사 범위, 미확인·권한·충돌, 개발 경로 제안, 다음 한 행동. 코드 또는 민감 정보는 필요한 업무 환경에서만 보존한다. 읽기 전용 단계에서는 문서 파일 생성도 하지 말고 사용자에게 검토용 초안을 반환한다.

## 8. 단계별 실행 및 게이트

| 단계 | 수행 | 완료 근거 |
|---|---|---|
| G0 | 현행 코드/환경·기존 조사 대조 | 활성·개발·공개본 구분, 근거 기반 경로 및 위험 |
| G1 | 승인된 개발 checkout에서 문서 구축, 프로젝트 설정 | VIEWER_CONTEXT 및 상세 가이드 source revision 일치, 기능별 위치 샘플 검증, 사용자 프로젝트 첨부 |
| G2 | 기존 Skill Management Work의 시범 구현 | 기존 설계·리뷰 지적과 G0 확인, 격리 코드·diff·시험·브라우저 결과 |
| G3 | 업무 GPT 결과 판정 및 사용자 확인 | 핵심 기능 회귀, 권한/보안, 문서 갱신, 재개 가능성, rollback 검증 |
| G4 | 승인 후 개발·유지보수 책임 전환 | 소유자, 배포 경로, 버전 정책·롤백·기존 updater 충돌 방지 확정 |

G1: G0 결과 수락 후에만 쓰기 범위 확정. Qwen이 개발 폴더에 docs 및 기존 시험 구조를 재사용해 가이드를 작성하고, 실제 소스의 대표 기능 3개 이상과 파일·심볼·연계·시험 경로를 직접 대조한다. 업무 GPT가 문서만 읽고 수정 위치·영향 범위·검증을 설명할 수 있는지 평가한다. 틀린 지도는 보완하고 다시 전달한다.

G2: Skill Management는 기존 설계/리뷰 및 G0 결과로부터 최소 조회 기능을 선정한다. read-only, 서버 ACL fail-closed, 권한 변경 시 캐시 파기, host/installed/active/release 버전 구분, 기존 provider 사용, 상태 UNKNOWN/오류/갱신 시각을 표시한다. 실제 인터페이스 불명 시 조사로 복귀. Job 실행 버튼 또는 설치/쓰기 권한을 추가하지 않는다. UI와 API 변경은 허용 범위에서만 한다.

G3: 이전과 이후의 변경 수, 재작업 횟수, 완료까지의 사용자 전달 횟수, 실패·회귀 건수, 문서 정확성 및 새로운 GPT 세션 재개 성공 여부를 기록한다. 비교 기준선 없으면 정량 효과 미판정. 시범 성공 전 전면 이관하지 않는다. 실패 시 같은 Work에서 수정하거나 설계 GPT와 역할을 재조정한다.

G4: 단일 개발 소유자 및 배포 책임을 명시하고 같은 파일 병렬 변경을 금지한다. 기존 승인된 릴리스 경로·manifest·버전 체계를 확인 후 사용. 공개 ZIP 사용이 필수인 기존 updater 경로는 업무 코드 반출 여부부터 판단하고 공개 불가 시 내부 승인 경로를 검토한다. 개발 후보와 활성본을 분리하며 기존 패키지·운영 설정 백업/복원과 update lock을 검증한다. 배포 승인 없으면 운영본 유지. 프로젝트 설정·설계 문서 게시와 실제 운영 전환은 별개다.

## 9. 반복 개발 워크플로우

사용자 요구 → 업무 GPT가 최신 context/Work 확인 → 요구·범위/수락 기준 → 로컬 Qwen 조사 필요 시 읽기 프롬프트 → 사용자가 결과 전달 → 업무 GPT 구현 프롬프트 → Qwen 격리 개발 및 테스트 → diff/근거/문서 업데이트 → 사용자 결과 전달 → 업무 GPT 판정 → 필요 보완 → 사용자 실제 화면 확인 → 별도 승인된 릴리스 → 운영 readback 및 다음 context.

구현 프롬프트 필수: Work ID, 정확한 대상 revision, 허용 경로와 비변경 범위, 확인된 파일/심볼, 기능별 기대 결과, 회귀/보안/롤백 시험, 실행 제한, 회신 양식. Qwen 회신: 입력/출력 revision, 변경 파일 및 요약, 테스트 명령과 실제 PASS/FAIL/SKIP/NOT_RUN, 증거 위치, 미검증·위험, VIEWER_CONTEXT revision, 다음 한 행동.

기존 Kernel Work에 결정·시험·Evidence 보존. 사용자는 전달만 맡으며 가이드 유지/버전 계산은 Qwen이 수행한다. GPT 새 대화는 최신 문서와 해당 Work 요약으로 재개한다.

## 10. 회귀 및 수락 체크리스트

- 기존 Work 탐색, Knowledge 표준 섹션/링크, Markdown 렌더링, MSC HTML/SVG, Recovery 및 Source Map 메뉴/권한/정합성, 오늘의 업무, 설정, 조건부 편집의 정상/거부 경로.
- 신규 Skill Management의 정상/빈 데이터/오류/권한 거부/캐시 만료/호스트 불일치 및 공개·설치·활성 버전 차이. 실제 서버 ACL 및 권한 거절 후 민감 캐시 삭제.
- 기존 브라우저 테스트 및 작은 화면/데스크톱에서 실제 화면 확인; 합성 fixture와 실데이터 검증을 구별. 운영 데이터 쓰기 시험은 별도 승인 및 격리 fixture.
- 개발·운영 경로 분리, 기존 활성본 변경 없음, updater 동시 실행 충돌/락·롤백은 승인된 환경에서 확인. 실운영 Cron/Job 호출은 별도.
- 문서의 source revision, 실제 파일/심볼, 시험 결과·Work 역링크를 대조. 새 GPT 창에서 기존 대화 없이 같은 변경 범위를 재현할 수 있는지 검증.
- G3 수락: 필수 회귀/보안 PASS, 미실행 필수항목 없음, 사용자 UI 수락, 가이드 최신, 복구 가능, 실제 승인 범위 확인. 하나라도 누락 시 전면 이관 보류.

## 11. 사전 위험 점검

| 위험 | 통제 |
|---|---|
| 설치본 직접 수정/Updater 덮어쓰기 | 개발 정본 분리, 실제 update 대상 확인, 배포 승인 및 복원 |
| GPT 첨부 문서 노후화 | Qwen이 같은 revision의 통합 context 생성, 사용자 교체, stale 시 중단 |
| Qwen 허구 코드 위치/불완전 시험 | 파일·심볼 근거 샘플, 실제 명령/결과, 미검증 표기 |
| 설계 GPT와 업무 환경 병렬 변경 | 시범 범위 단일 소유자, 기존 Work와 고정 revision, 통합 게이트 |
| Viewer가 타 스킬 역할 흡수 | REUSE→CONNECT→입증된 gap만 EXTEND, 운영 기능 읽기 전용 |
| 기존 Job/독립 리뷰 중복 | 기존 ID/영수증 조회, 임의 재호출 금지 |
| 운영 권한 확대·공개 반출 | 서버 ACL, 별도 승인, 비민감 인계만 공개 |
| 사용자 수동 전달 과부하 | 단일 VIEWER_CONTEXT, 작은 구현 단위, 결과 통합 |
| 이관 품질 미입증 | G2·G3 시범 결과로 G4 결정, 실패 시 기존 방식 유지 |

문서 검토에서 위 통제를 반영했다. 현장 경로, 실제 활성 코드, Qwen 품질, 상세 설계 원본, 운영/회귀시험은 아직 미검증. 신규 독립 리뷰 및 Job 실행은 이 인계 범위 밖이다.

## 12. 다음 한 행동

업무 GPT가 §1과 §7을 읽고 기존 G0 근거를 재사용한 읽기 전용 조사 프롬프트를 제공한다. 사용자 전달 후 실제 조사 결과를 기준으로 G1 문서 저장 위치와 프로젝트 설정을 확정한다. 그 전에는 운영 설치, 코드 수정, 시범 개발 또는 전면 이관을 완료로 보고하지 않는다.
