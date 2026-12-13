# 반영된 CL·PR 목록의 Workspace 이슈 히스토리 편입 인계서

- r0002 · 2026-12-14 KST · 기존 Work `L1-WORKSPACE-RAG-20261111-001`
- 수신 업무 GPT, Linux Agent/OpenCode
- 정식 독립 R1은 r0001에 대해 **보완 필요**로 판정했다. 아래 설계에 차단 3건과 비차단 제안 9건을 반영했다. 사내 G0·E3·실제 쓰기·Viewer 조회와 r0002 독립 검증은 `NOT_RUN`이다. [R1 결과](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/d7bab782ab0cee5d27fe8d8c0082f2b5add6146a/collab/reviews/REQ-L1-CLPR-WORKSPACE-HISTORY-INTAKE-R1-20261214/REVIEW_RESULT_1.md) · [영수증](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/d7bab782ab0cee5d27fe8d8c0082f2b5add6146a/collab/receipts/REQ-L1-CLPR-WORKSPACE-HISTORY-INTAKE-R1-20261214/RECEIPT_1.md)

## 1. 사용자 요청과 첫 파일럿

사용자가 “이미 반영한 이 CL·PR 목록을 이슈별로 묶어서 l1-workspace에 업데이트해줘”라고 한 번 요청하면, 업무 GPT가 승인된 Linux 실행 범위와 붙여넣을 입력을 정리한다. Linux Agent는 권한 있는 기존 스킬로 **변경 출처 확인 → 이슈·기존 Work 대조 → 읽기 전용 미리보기 → 승인 범위의 참조 추가·재조회**를 진행한다. 회신에 Work ID, 추가하거나 재사용한 참조, Evidence 상태, Viewer 조회 상태와 보류 이유를 남긴다.

첫 파일럿은 **실제 이슈 한 건과 확인된 기존 Work 한 건**이다. 이슈를 입증하는 CL과 PR이 복수일 수 있으며, **각 CL·PR 참조는 한 Work에만 귀속**돼야 한다. 이 파일럿의 완료 기준은 기존 Work에 누락된 참조를 추가하고, 같은 참조를 원장에서 다시 읽어 확인하는 것이다. 기존에 검증된 Evidence는 링크할 수 있다. 신규 Work 생성, 신규 Evidence 등록, 팀 지식 게시, Job 실행은 첫 파일럿 쓰기 범위에 포함하지 않는다.

사용자의 쓰기 의도가 명확하고 기존 승인된 Workspace 참조 추가 경로가 검증되면 한 번의 요청으로 처리할 수 있다. 단순 조회·정리 요청과 권한이나 승인 범위가 확인되지 않은 쓰기는 미리보기까지 진행한다. 업무 GPT에서 사용자가 Linux에 텍스트를 전달하는 기존 경로를 기본으로 사용한다.

## 2. 참여 스킬과 확인된 기반

| 역할 | 처리 |
|---|---|
| `p4-code-owner` | 회사에서 인가된 조회로 submitted CL·서버 별칭·파일별 revision과 integration 계보를 확인한다. |
| `l1-github` | 병합(merged) 여부, 정규 PR URL, 대상 브랜치와 실제 적용 commit을 확인한다. PR head와 target 적용 SHA를 각각 기록한다. |
| `l1-fix-workflow` | 검증된 입력을 이슈별로 정리하고 기존 Work를 찾는다. 공개 v1.6.76 개발 후보의 `clpr-issue-plan`은 읽기 전용 계획, `clpr-existing-work-link`는 고유한 기존 Work 참조 연결 Preview 및 명시적 `--commit` 진입점이다. |
| `code-analyzer` | 같은 source revision과 범위의 기존 분석을 우선 사용한다. 별도 승인된 분석 범위에서 실제 근거가 부족한 사례만 수정 전후를 확인한다. |
| `work-ledger-kernel` · Viewer | Kernel이 기존 Work 참조와 허용된 Evidence를 관리한다. Viewer는 Work·Evidence를 기존 권한으로 읽는다. |

GPT가 공개 ZIP에서 Workflow v1.6.76의 두 진입점과 Kernel v0.7.47의 `work_reference_find` facade를 정적으로 확인했다. 리뷰어가 읽은 입력에는 해당 코드가 포함되지 않았으며, 위 공개 후보가 사내에서 실제 쓰이는지 G0에서 확인한다. facade가 없거나 반환 계약이 맞지 않으면 해당 호출을 보류한다. 과거 v1.6.69·v0.7.39 개발 후보의 합성 E2는 Python 3.10·3.11에서 각각 6/6 PASS였고, 확대 회귀에는 기존 실패 2건이 남아 있다. 실제 E3와 신규 Evidence 등록은 별도 단계다. [Workflow 개발 ZIP](https://github.com/wonhwipark/L1Work/blob/a4a85bca4efbad536262165077d8b0f0437de761/l1-fix-workflow_v1_6_76_1209_development.zip) · [Kernel ZIP](https://github.com/wonhwipark/L1Work/blob/a4a85bca4efbad536262165077d8b0f0437de761/work-ledger-kernel_v0_7_47_1124.zip) · [E2 결과](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/d7bab782ab0cee5d27fe8d8c0082f2b5add6146a/collab/projects/L1-WORKSPACE-RAG-20261111-001/GPT_CLPR_WORK_EVIDENCE_E2_DEVELOPMENT_RESULT_r0001_20261115.md)

Issue Analyzer는 로그로 현상을 다시 확인하는 승인된 작업에서, Channel Recovery는 보호·복귀 판단에서, Knowledge Updater는 확정 Work를 재사용 지식으로 정리하는 작업에서 호출한다. 각 결과는 기존 승인을 받은 경로에 연결한다.

## 3. 출처 고정과 귀속 판정

1. P4는 `p4:<server_alias>:<submitted_CL>`과 파일별 revision 및 실제 이전 revision을 고정한다. 신규 파일의 이전 revision은 해당 없음으로 기록한다. 삭제·이동, integrate/branch로 섞인 revision은 파일 역할과 계보를 확인한 범위까지 사용한다. 이전 코드·계보가 불명확하면 코드 판단을 미확인 또는 추론으로 남긴다.
2. GitHub는 정규 PR URL, 원본 repo, merged 여부, 대상 브랜치, 실제 적용 commit을 고정한다. squash/rebase는 원래 head와 target 적용 commit을 구분한다. closed-unmerged 및 적용 commit 미확인은 그 상태를 남긴다. revert가 확인되면 과거 병합 사실과 현재 적용 상태를 분리한다.
3. Jira 원문과 승인된 변경 근거에서 PR·CL을 양방향 조회한다. 공식 integration 또는 명시적 교차 링크로 같은 이슈를 확인한다. 모듈·제목·증상·추론 Jira는 후보 검색에 사용한다.
4. Kernel 조회는 보관 Work 포함(`include_archived=true`), 조회 한도 미도달 또는 검증된 전수 조회, 잘림·권한 거부·읽기 오류 없음이 확인돼야 완전하다. 공개 Kernel 후보는 레코드 조회 예외가 발생한 Work를 건너뛸 수 있으므로, **반환 건수와 잘림 여부만으로 완전성을 판단하지 않는다.** 기존 조회 경로에서 스캔 누락 여부를 확인할 근거가 필요하다. 완전성이 불명확하면 0건을 Work 부재로 처리하지 않고 미리보기 상태에서 보류한다.
5. 완전한 조회에서 참조별 단일 Work 귀속이 확인되면 해당 Work를 Preview 대상으로 선택한다. **CL 또는 PR 하나가 둘 이상의 서로 다른 Work 후보에 귀속되면 `HELD_MULTI_ISSUE` 의미로 보류한다.** 모든 후보 Work ID와 수정·적용 범위 근거를 반환하고 해당 참조 추가·신규 Work·자동 병합은 각각 0건으로 유지한다. Work 부재가 확인돼도 첫 파일럿은 후보와 근거만 반환한다.

## 4. 쓰기 직렬화, 재조회와 이어받기

### 4.1 Work 간 귀속 보호

Workflow의 승인된 쓰기 주체가 **Workspace 전체에서 적용되는 단일 writer 또는 동등한 직렬 처리**로 같은 참조의 경쟁 쓰기를 막는다. 자동과 수동 경로가 같은 저장소에 쓰는 범위에서 보호가 실제로 공유되는지 확인한다. Work별 잠금은 개별 Work 보호에 사용한다. 기존 보호 경로를 확인할 수 없으면 읽기 전용 Preview까지 진행한다.

검증된 직렬 처리 아래 대상 참조의 기존 모든 Work 귀속을 다시 조회한 직후 누락 참조만 적용한다. 저장 직후 보관 Work까지 포함한 전체 재조회에서 참조가 정확히 한 Work에만 있는지 확인한다. **저장 전 보호와 저장 후 재조회가 모두 필요하다.** 이중 귀속이 보이거나 재조회가 불완전하면 `CHECK_REQUIRED` 의미로 기록하고 추가 쓰기를 중지한다. 다른 Work의 참조를 자동 삭제·이동하지 않는다. 상태 용어는 기존 Work 상태나 회신 필드에 매핑한다.

### 4.2 참조와 Evidence

- 첫 파일럿은 승인된 참조 추가와 재조회로 종료한다. 같은 출처·Work·revision의 기존 검증 Evidence가 있으면 그 ID를 링크한다.
- 신규 Evidence는 별도 승인 범위에서만 검토한다. G0에서 실제 생산자·종류·단계 조합과 허용된 등록 경로를 확인한다. 과거 CL·PR 또는 분석 결과를 `delivery`, `change_provenance`나 다른 생산자 이름으로 등록하지 않는다. 허용된 Work 문서 링크는 출처를 제공한다. 링크만으로 기술 검증을 승인하지 않는다.
- 증상·원인·수정 동작·시험·현재 적용성을 각각 기록한다. CL 제출과 PR 병합은 반영 이력이다. 원인 확인과 시험 합격에는 각자의 근거가 필요하다. 근거 부재 시 해당 속성은 `UNKNOWN` 또는 `INFERENCE`로 남긴다.

### 4.3 중단과 재시도

기존 접수·실행 기록에 **Work ID, 정규 참조, 승인 대상 revision, 마지막으로 재조회가 확인된 단계와 결과**를 남긴다. 재개 시 그 기록과 원장 참조를 대조하고 저장된 항목을 재사용한다. 쓰기 여부를 확인할 수 없으면 자동 재호출을 멈춘다.

별도 승인된 Evidence 경로의 재개는 기존 통합 인계의 **Work·run ID·보고서 SHA-256·코드/빌드 revision·Provider 버전**을 대조한다. 동일 실행과 동일 근거면 기존 Evidence를 반환한다. 같은 실행에서 해시·버전·귀속이 바뀌면 `CHECK_REQUIRED`로 두고 이전 기록을 보존한다. 참조 등록이 성공하고 Viewer나 분석 단계만 실패했다면 해당 실패 단계만 확인한다.

## 5. G0 요청과 수락 시험

> Work가 한 건으로 확정되는 기존 CL·PR 사례를 기준으로 읽기 전용 G0를 준비해 주세요. 실제 Linux 활성 Workflow와 Kernel에 두 CL/PR 진입점 및 work_reference_find facade가 있는지, 보관 Work·조회 잘림·권한/읽기 오류를 확인할 수 있는지 원본과 근거를 읽어 주세요. 같은 Workspace의 쓰기 경로에 공통 적용되는 직렬화와 저장 후 중복 재조회, 기존 실행 기록의 재개 근거, P4 historical revision 및 GitHub 실제 적용 commit 조회, Viewer 권한을 확인해 주세요. 과거 baseline 실패인 이슈 요약의 잘못된 매칭 문구와 gs10 resume WORK_NOT_FOUND가 실제 Work 선택·재개·참조 쓰기·Export에 미치는 영향을 분류해 주세요. 영향이 불명확하거나 파일럿 경로에 영향을 주면 쓰기 전 확인·해소가 필요합니다. 기존 근거와 확인할 담당, 다음 행동 하나만 회신해 주세요.

G0에서 확인된 읽기·쓰기 능력을 기록하고, 승인 범위에서 단일 Work 파일럿과 다음 음성 시험을 구분해 보고한다.

| 검증 범위 | 수락 조건 |
|---|---|
| 첫 파일럿, 단일 이슈·기존 Work 1건 | 각 CL·PR의 귀속이 이 Work 한 곳에만 있으며 누락 참조가 추가되고 재조회된다. 신규 Work와 신규 Evidence 0건. Viewer 조회와 기존 Evidence 링크는 각각 결과를 남긴다. |
| E3 동시 요청·다른 Work 후보·재전달 | 직렬화가 확인된 상태에서 같은 참조가 한 Work에만 존재한다. 쓰기 직후 중단·응답 유실 후에도 재조회로 같은 참조를 확인한다. 이중 귀속 감지 시 `CHECK_REQUIRED`, 자동 정리 0건. |
| 음성, CL 또는 PR 1건에 후보 Work 2건 | `HELD_MULTI_ISSUE`. 참조 추가·신규 Work·자동 병합 0건. 두 후보 ID와 각 수정 범위 근거를 회신한다. |
| 음성, 보관 Work 누락·한도 도달·부분 응답·읽기 오류 | 검색 완전성 미확인으로 Preview에서 보류. 0건 결과를 Work 부재로 확정하지 않으며 쓰기 0건. |
| 음성, 비승인 Evidence 슬롯·생산자·Work 문서 링크 | 신규 Evidence 0건. `delivery`·`change_provenance`·다른 생산자 경로 사용 0건. 근거가 부족한 원인·시험은 `UNKNOWN` 또는 `INFERENCE`. |
| 출처 경계, P4 신규·삭제·이동·혼합 revision | 이전 revision 해당 없음과 미확인을 구분한다. 미확인 계보에서 코드 원인 확정 0건. |
| 출처 경계, closed-unmerged·squash/rebase·revert | 원래 head·실제 적용 commit·현행 적용성을 구분한다. 반영 상태만으로 원인 확인·시험 PASS 0건. |
| 음성, P4·PR 읽기 거부 또는 Work 쓰기 거부 | 영향받은 조회·쓰기를 보류한다. 읽기가 불완전한 참조와 쓰기가 승인되지 않은 Work에 변경 0건. |
| Viewer 조회 실패·권한 거부 | 이미 재조회한 참조는 보존한다. Viewer 미확인·거부·확인된 부재·조회 실패를 구분하고 해당 조회 단계만 확인한다. |
| 경계, L1Hub·Job-list·팀 Knowledge | 이 파일럿 입력으로 L1Hub 게시·설치/활성화 변경, Job-list 설치·활성화·실행, 팀 Knowledge 게시가 각각 0회다. |

## 6. R1 반영과 고정 근거

| R1 항목 | 판정과 반영 |
|---|---|
| B-1 다중 귀속 | 수용. 단일 Work 귀속만 파일럿 쓰기. 다중 후보 보류와 두 후보 반환을 §3·§5에 명시. |
| B-2 Work 간 직렬화 | 수정 수용. 저장 전 직렬화와 저장 후 중복 검사를 둘 다 요구한다. §4.1과 E3 기준에 반영. |
| B-3 참조와 Evidence | 수용. 참조 재조회까지 파일럿 완료, 기존 Evidence 링크 선택, 신규 Evidence 위장 등록 차단. §1·§4.2·§5에 반영. |
| 비차단 1~9 | 활성 버전·facade와 조회 완전성 §2~3·§5, 재개 키 §4.3, 소스 예외·승인·권한·경계·파일럿 범위 §1·§3·§5, 아키텍처 원본 및 기존 회귀 실패 §5~6. |

R1에서 지적한 두 아키텍처 링크의 commit은 다르지만 원본 바이트와 Git blob `b61e19eeac06d524c627657ff63c9a081e037686`은 동일하다. 이 문서는 리뷰 입력에 고정했던 CoWork 원본을 가리킨다. L1Work의 아키텍처 미러도 같은 blob을 확인했다. R1의 아키텍처 열람 범위는 발췌였으며 본문 전체 또는 AR별 독립 확인은 미실시다.

- [R1 대상 r0001 인계서](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/d314271a4a7a750d511e9fea9fb9598ef393e94b/collab/projects/L1-WORKSPACE-RAG-20261111-001/L1_CLPR_WORKSPACE_ISSUE_HISTORY_INTAKE_HANDOFF_r0001_20261214_KST.md)
- [R1 고정 통합 아키텍처 r0006](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/cbbc36ae112ca183ce3b28c180b55d6e38e0ec18/collab/projects/COWORK-SKILL-DISCOVERY-20261112-001/CoWork_L1_Integrated_Architecture_20261125_KST.html)
- [기존 CL·PR 구현·회귀 인계](https://github.com/wonhwipark/L1Work/blob/a4a85bca4efbad536262165077d8b0f0437de761/handoffs/L1_CLPR_ISSUE_ANALYSIS_IMPLEMENTATION_AND_REGRESSION_ONESHOT_r0001_20261114.md) · [확대 회귀와 잔여 게이트](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/d7bab782ab0cee5d27fe8d8c0082f2b5add6146a/collab/projects/L1-WORKSPACE-RAG-20261111-001/GPT_CLPR_EXPANDED_REGRESSION_AND_REMAINING_GATES_r0001_20261115.md)
- [이슈 분석·Recovery·Knowledge 통합 인계 r0002](https://github.com/wonhwipark/L1Work/blob/a4a85bca4efbad536262165077d8b0f0437de761/handoffs/L1_ISSUE_ANALYSIS_RECOVERY_KNOWLEDGE_DESIGN_HANDOFF_r0002_20261211_KST.md#L29)
