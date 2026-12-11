# L1 이슈 분석·Recovery·Knowledge Updater 통합 설계 인계서

2026-12-11 KST · r0002 · 설계 GPT → 업무 GPT / Windows Claude Code · 기존 설계 Work `L1-WORKSPACE-RAG-20261111-001`

Issue Analyzer 결과는 해당 `l1-workspace` Work에 한 번 등록한다. CL/PR에서 시작한 분석에 Jira가 나중에 붙으면 기존 Work를 찾아 참조만 연결한다. 귀속이 불명확한 분석은 기존 실행 기록에서 보존하고, 귀속 확정 뒤 같은 결과를 등록한다. Recovery 보호·복귀 판정은 같은 Work에 첨부한다. 팀 이슈 히스토리는 기술 검증 기록이 있는 주장만 기존 Knowledge Updater 경로로 선별한다.

**인계 상태** · r0001의 독립 R1은 `CHANGES_REQUIRED`였다. r0002에 차단 3건, 수용한 주요·경미 보완과 추가 실행 식별 규칙을 반영했다. 독립 리뷰의 검토 대상은 r0001이다. r0002 문서는 설계 인계에 사용하며, 사내 활성본 확인·구현 적합성·G0~G4 및 실제 수락 시험은 미확인 또는 `NOT_RUN`이다. [고정 R1 결과](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/f3b2d9e333fd264525ae2eec73401b5d03b25d89/collab/reviews/REQ-L1-ISSUE-RECOVERY-KNOWLEDGE-WORKFLOW-DESIGN-R1-20261211/REVIEW_RESULT_1.md) · [R1 영수증](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/f3b2d9e333fd264525ae2eec73401b5d03b25d89/collab/receipts/REQ-L1-ISSUE-RECOVERY-KNOWLEDGE-WORKFLOW-DESIGN-R1-20261211/RECEIPT_1.md)

## 1. 대상과 책임

| 대상 | 유지할 동작과 책임 |
|---|---|
| Issue Analyzer · Code Analyzer · Git/P4 | Issue Analyzer는 로그·SDM의 관측과 분석을 제공한다. CL/PR 분석에는 실제 변경 근거와 필요한 Code Analyzer 결과를 사용한다. 동일 빌드·범위에서 검증 가능한 기존 분석이 있으면 참조를 재사용한다. |
| Workflow · Kernel | Workflow가 기존 Work를 조회·선택하고 허용된 범위에서 생성·참조 연결을 조율한다. Kernel이 Work 식별값, 수명주기, Evidence 등록·조회·저장과 기존 잠금을 소유한다. |
| Recovery | 이슈의 Seed 분석 근거를 참조한다. Recovery를 수행한 경우 보호·복귀·반례·유사 후보 판정을 같은 Work에 첨부한다. |
| Knowledge Updater · `l1sw-dev-knowledge` | Updater가 검증된 Work/Evidence를 그룹의 기존 이슈 히스토리로 매핑한다. 기존 Reader, 비교, Preview, 승인 및 승인된 writer를 사용한다. 그룹 정본은 게시 revision으로 원래 Work와 연결한다. |
| Viewer · CoWork | Viewer는 기존 Work/Evidence와 Recovery 조회를 사용한다. 승인된 결과 교환이 필요할 때 CoWork 결과 수신 계약을 적용한다. Windows Claude Code는 계획과 검토, Linux Agent/Qwen은 실제 분석·개발을 맡는다. 업무 GPT·사용자 텍스트 전달이 기본이며 L1Hub 파일 교환과 Job List는 승인된 선택 경로다. |

## 2. 기존 Work 조회와 귀속

1. 명시된 Work ID와 Jira 키로 기존 참조를 조회한다. PR은 정규 절대 URL과 실제 적용 SHA, P4 CL은 서버 별칭이 포함된 참조와 submitted/file revision을 사용한다. 보관 Work의 참조도 중복 확인에 포함하고 재개 가능 여부는 기존 수명주기 정책으로 판단한다.
2. **신규 생성 여부를 정하기 전에 확인된 교차 참조를 양방향으로 조회한다.** Jira가 들어오면 Jira 원문 또는 승인된 근거가 가리키는 PR/CL의 기존 Work도 조회한다. 처음 PR/CL이 들어오면 승인된 원문에 연결된 Jira의 기존 Work도 조회한다. 제목·모듈·증상·조회 시 추론된 Jira는 후보 단서로만 쓴다. CL/PR 하나가 여러 이슈에 해당하면 실제 수정 범위와 적용 제품·브랜치를 확인한다.
3. 확인된 동일 이슈가 기존 Work 한 건에 귀속되면 그 Work를 사용하고, 새 Jira나 PR/CL 참조가 있을 때만 기존 참조 추가 경로로 등록·readback한다. 예를 들어 CL로 먼저 만든 Work가 있고 나중 Jira가 해당 CL의 같은 이슈를 명시하면 Work 생성은 0회다. Jira가 먼저 온 뒤 PR/CL이 붙는 경우도 같은 규칙을 적용한다.
4. 서로 다른 Work가 후보로 남거나 교차 참조가 충돌하거나 필요한 조회를 끝내지 못하면 사용자 또는 기존 담당자에게 후보와 차이를 돌려준다. 이번 접수에서 자동 병합·신규 생성·Evidence 등록을 보류하고 §3의 기존 실행 결과를 보존한다.
5. 기록 요청 범위에서 실제 이슈가 식별되고 기존 Work 부재를 확인하면 기존 조건부 생성 또는 승인된 단일 접수 경로로 Work를 한 번 생성한다. 동시 접수에서는 인가된 기존 잠금·직렬화 범위에서 조회와 귀속·생성을 보호하고 생성 직전에 다시 확인한다. 직렬화 수단이 확인되지 않으면 신규 생성을 보류한다. Jira 없는 CL/PR도 식별 가능한 이슈면 그 참조로 연결한다. 번호만 있거나 일반 리뷰·리팩터링이면 이슈를 추정해 만들지 않는다.

[기존 CL/PR 인계 §B](L1_CLPR_ISSUE_ANALYSIS_IMPLEMENTATION_AND_REGRESSION_ONESHOT_r0001_20261114.md#L28)

## 3. 분석 결과 식별, 보존과 재개

- **Worker 실행**은 이미 기록한 같은 Work의 Evidence ID와 저장본을 먼저 읽는다. Linux 재접수나 Windows 재검토에서 같은 보고서를 단독 경로로 다시 등록하지 않는다.
- **단독 Issue Analyzer 완료 실행**은 확정 `pipeline_state.json`의 실제 Jira·run ID·최종 보고서와 선택한 기존 Work를 대조한다. 공개 Workflow v1.6.76의 `attach-followup --pipeline-state`는 기존 Work와 실제 Jira를 요구한다. 기존 Preview → 허용된 Kernel 쓰기 → readback을 사용한다. 초안·quick 결과는 완료 보고서로 등록하지 않는다. 원인이 미확정인 완료 분석에는 관측·가설·미확인 상태를 보존한다.
- **같은 실행의 재접수**는 Work 귀속·`run_id`·확정 보고서 SHA-256·빌드/코드 revision·Provider 버전을 대조한다. 모두 일치하면 기존 Evidence를 반환하고 실행·등록은 추가 0회다. 같은 run ID에서 보고서 해시·빌드·Provider 버전이 다르면 `CHECK_REQUIRED`로 두고 덮어쓰기와 재실행을 보류한다. 별도 run ID가 실제 재분석으로 확정되면 보고서 바이트가 같아도 실행 계보를 각각 연결한다. 과거 Evidence는 그 실행의 이력이고 새 빌드의 적용성은 별도 판정한다.
- **귀속 보류**면 기존 승인된 분석 실행 기록에 `run_id`, 확정 보고서의 보호된 참조와 SHA-256, 입력 범위·소스/빌드·실제 생산자, 남은 귀속 후보를 보존한다. 기존 상태·보존 규칙을 사용한다. 처음 저장할 때 참조와 바이트가 조회되는지 확인한다. Windows에 전달할 때는 승인된 참조와 상태 요약만 사용한다.
- **보류 재개**는 기존 접수·실행 기록부터 읽는다. 귀속이 정해지면 같은 run ID와 해시를 재확인해 새로 확정된 Work에 기존 산출물을 붙인다. 유효 보존본이 있으면 분석 추가 실행 0회다. 저장본이 없거나 해시가 어긋나면 누락·상충을 기록하고 기존 복구 경로를 확인한다. 자동 재분석 전에 명시적인 새 실행 판단이 필요하다. Work 등록 후 L1Hub 게시나 Windows 수신만 실패했으면 기존 결과·영수증을 재사용해 실패한 단계부터 재개한다.

[Issue Analyzer 연동 §2~4](L1_ISSUE_ANALYZER_L1HUB_WINDOWS_VIEWER_INTEGRATION_HANDOFF_r0002_20261210_KST.md#L35)

## 4. CL/PR 분석과 Recovery 연결

CL/PR 분석은 실제 변경 범위에서 수정 전·후·현재 소스와 원인 주장의 근거 수준을 구분한다. Git PR head와 target 실제 반영 SHA, P4 submitted CL과 file revision을 각각 확인한다. 로그에서 추가 관측이 필요한 경우 기존 로그 근거의 유무를 먼저 확인한다. 사용자가 CL/PR 분석만 요청한 경우 그 범위에서 마치며, 보호·복귀 판단을 수행한 경우에만 Recovery 보고서를 작성한다.

| 출력과 실제 생산자 | Work의 등록 진입점 | 등록 기준 |
|---|---|---|
| Issue Analyzer 로그 분석 | Workflow Worker의 기존 등록 또는 단독 완료 실행의 기존 `attach-followup` 경로 | 실제 `issue-analyzer` 결과와 현행 `issue_analysis` 계약을 대조한다. 단독 완료 경로에는 실제 Jira와 기존 Work가 필요하다. |
| CL/PR 코드·변경 분석 | 승인된 기존 Workflow/Kernel Evidence 경로 또는 허용된 기존 Work 분석 문서 | 실제 생산자와 산출물 조합이 현행 registry에서 허용될 때 그 조합으로 등록한다. 코드에서 확인한 범위와 런타임 미확인을 표시한다. 타입 매핑이 없으면 Work 문서에 실제 근거를 참조한다. 문서 자체를 검증 근거로 승격하지 않으며, §5의 기존 Evidence와 검증 판정이 연결된 경우에만 그룹 후보로 쓴다. |
| Recovery 보호·복귀 판정 | Kernel의 Recovery 전용 Preview·등록, 지원되는 경우 기존 Workflow `attach-evidence` 연결 | 실제 `l1-channel-recovery`의 `recovery_analysis` 부가 Evidence로 처리한다. 증상·원인·코드 위치는 기존 이슈 분석 근거를 참조한다. 별도 이슈가 확인되지 않은 유사 경로는 후보로 유지한다. |

**공개 후보의 연결 차이.** Kernel v0.7.47에는 Recovery 전용 등록이 있고 Recovery용 Workflow v1.6.75 후보에는 호출 분기가 있다. 공개 Workflow v1.6.76에는 그 분기가 없고 현재 첨부 진입점은 `code-analyzer`와 `hld-composer`를 허용한다. 사내 설치본에 연결이 이미 있으면 재사용한다. 같은 누락이 입증되면 **승인된 현행 Workflow 위에 v1.6.75 후보의 Recovery 분기만 이식**한다. 기존 인증 writer, `attach-followup`, 기존 첨부 Provider, Kernel 권한 및 실패·재시도 계약을 보존한다. 한 조합에서 각 정상 진입점과 영향받는 회귀를 확인한다. 사내 지원이 확인되지 않은 슬롯·API는 G0 미확인으로 남긴다.

[Recovery r0015 §2](L1_CHANNEL_RECOVERY_LOW_LLM_INTEGRATED_DESIGN_HANDOFF_r0015_20261202_KST.md#L26) · [Recovery 등록 구현 근거](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/f3b2d9e333fd264525ae2eec73401b5d03b25d89/collab/projects/L1-WORKSPACE-RAG-20261111-001/GPT_RECOVERY_WORKSPACE_DEVELOPMENT_RESULT_r0001_20261120_KST.md#L36) · [Workflow v1.6.76 공개 후보](https://github.com/wonhwipark/L1Work/blob/f46f104db64d29d9e8942f32365c73c8c3898f2d/l1-fix-workflow_v1_6_76_1209_development.zip)

## 5. 검증된 팀 이슈 히스토리 선별과 게시

### 5.1 그룹 후보 진입 조건

- 사용자의 지식화 요청 또는 기존 승인된 선별 요청을 받아 같은 Work와 원본 Evidence를 조회한다. **`AUTO_CANDIDATE`만 있거나 Work 문서만 있으면 그룹 후보·Preview·게시 0회**다.
- 담당자가 원인 주장, 적용 RAT·제품·variant·소스/빌드, 해당 코드/로그 근거와 한계를 대조해 기존 검증 판정 경로에 남긴 경우에만 후보로 올린다. `HUMAN_CONFIRMED`는 공개 Kernel에서 확인한 예다. 업무 GPT가 사내에서 실제 신뢰 상태와 검증 권한 경로를 확인해 매핑한다. 코드로 검증한 내용은 그 범위와 런타임 미확인을 표시한다. 근거 부재·반증·현재 적용성 충돌은 기존 Work에서 근거를 정리한다.
- 원인 검증, 수정 반영, 시험 결과, 현재 적용성을 각각 기록한다. 검증된 원인이 재사용 가능하면 수정 대기 사례도 상태를 명시해 후보로 올릴 수 있다. 팀의 기존 이슈 히스토리 틀에 증상·발생 조건, 원인과 근거, 수정/보호 방법, 소스/빌드, 검증 상태·한계, Work/Evidence 링크를 매핑한다. 그룹으로 전달되는 자료는 기존 공유 범위를 따른다.

### 5.2 동일·갱신·충돌·신규

기존 그룹 Reader에서 원인 주장과 그 적용 범위, 대상 Knowledge·variant·기준 revision을 대조한다. Jira 번호·제목·모듈은 검색 단서로 쓴다. 수정·시험 상태는 기존 사례의 갱신 여부를 판단하는 값으로 사용한다.

| 대조 결과 | Updater 동작 |
|---|---|
| 동일 | 기존 기술 주장·적용 범위·상태가 일치하면 기존 고정 게시 링크를 연결한다. 그룹 게시 0회. |
| 갱신 | 같은 사례에 새 근거나 수정·시험 상태가 추가되면 해당 부분만 기존 템플릿으로 Preview한다. |
| 충돌 | 같은 범위에서 확인된 원인이나 출처가 상충하면 차이와 Evidence를 기존 승인 담당에게 전달한다. 자동 덮어쓰기 0회. |
| 신규 | 기존 사례나 variant 범위에 해당하지 않는 검증된 내용은 그룹의 신규/variant 규칙에 따라 Preview한다. |

### 5.3 게시와 링크 복구

대상 Knowledge·variant, 기대 기준 revision, 승인된 Preview 본문 SHA-256 및 승인 근거를 기존 게시 기록에 결속한다. 기존 승인 writer 게시 후 실제 원격 본문 해시와 고정 게시 revision을 확인해 Work 역링크를 남긴다. 응답이 유실되면 같은 대상과 본문 해시의 게시 영수증·원격 revision부터 대조한다. 이미 게시된 경우 링크만 복구한다. 새 변경이 없으면 기존 자료를 재사용한다. 게시 여부를 확정하기 어려우면 기존 기록을 더 확인하기 전 재게시를 보류한다.

Issue Analyzer의 로컬 Recall, Work/Evidence 검색과 그룹 지식 검색을 기존 용도에 맞게 재사용한다. Updater의 확장은 **검증된 Work → 기존 그룹 이슈 히스토리** 매핑이 실제로 빠졌을 때 그 부분으로 한정한다.

[기존 Updater·Workflow 연계 §1~3](L1_KNOWLEDGE_UPDATER_WORKFLOW_INHOUSE_HANDOFF_r0005_1111.md#L67)

## 6. 업무 GPT / Windows Claude Code 인계와 수락 기준

공통 호스트 셋업·권한·협업 범위는 **CoWork 셋업 r0011**을 적용한다. Issue Analyzer 연동 r0002는 **지정 Jira의 결과 게시·Windows 수신 계약**에 적용한다. 연동 r0002의 셋업 r0009 참조는 작성 당시 기준이며, 이번 인계의 공통 절차는 r0011의 대응 절을 적용한다. 두 파일은 `wonhwipark/L1Work` `main`의 `handoffs/`에 있다. [공통 셋업 r0011](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0011_20261211_KST.md) · [결과 연동 r0002](L1_ISSUE_ANALYZER_L1HUB_WINDOWS_VIEWER_INTEGRATION_HANDOFF_r0002_20261210_KST.md)

업무 GPT 또는 Windows Claude Code는 기존 근거로 사내 설치본의 Work 참조·등록, Recovery 연결, Updater 템플릿·writer, 승인·공유 범위를 읽기 전용으로 대조한다. 현재 근거로 확인된 진입점을 재사용하고, 차이가 있는 부분만 구현 필요 범위와 담당을 기록한다. Viewer 화면·Work 원장·Job을 이번 인계의 전제 변경으로 두지 않는다.

| 수락 사례 | 관측 기준 |
|---|---|
| Workflow Worker 분석과 단독 경로 재접수 · 실행 식별 | 기존 Work·run·Evidence 재사용, 등록·재분석 0회. 같은 run의 해시·빌드·Provider 상충은 `CHECK_REQUIRED`. 실제 다른 run이면 계보를 따로 연결한다. |
| CL/PR 먼저 → Jira 나중 및 역순 · 동시 접수 | 확인된 같은 이슈이면 Work는 1건이고 후속 접수의 신규 Work는 0회다. 새 참조만 추가한다. 다대다·상충 후보는 신규 생성·자동 병합 0회다. |
| 귀속 보류 → 확인 → 등록 | 기존 run ID와 보고서 해시가 등록 결과와 일치하고 재분석 0회다. 저장본 없음·변조·불명만 별도 사유로 표시한다. |
| 같은 Jira의 새 빌드 · CL/PR만으로 분석 | 이전 근거를 그 당시 이력으로 유지하고 현재 적용성을 따로 판단한다. 런타임 미확인, 가짜 Jira·Provider 사칭 0회가 확인된다. |
| Recovery 첨부와 Issue Analyzer 등록 | 동일 설치본에서 기존 Code Analyzer·HLD 첨부, `attach-followup`, Recovery 전용 분기가 정상 등록·readback한다. 실패 후 등록 단계만 재개하고 기존 Evidence를 보존한다. |
| 팀 후보 검증과 중복 판정 | `AUTO_CANDIDATE` 단독·Work 문서 단독 입력은 후보 및 Preview 0회. 검증된 원인과 수정 미완료를 따로 표시한다. 동일/갱신/충돌/신규를 각각 확인한다. |
| 그룹 게시 응답 유실 · 링크만 실패 | 동일 게시의 대상·승인 본문 해시·영수증과 원격 revision을 대조한다. 원격 게시가 확인되면 새 분석·새 게시 0회, 누락된 Work 역링크만 복구한다. |

## 7. R1 보완 대응과 확인 범위

| R1 항목 | r0002 위치와 처리 |
|---|---|
| B1 / B2 / B3 | §5.1 검증과 후보 진입, §2 교차 귀속, §3 보류 보존·재개 |
| B4~B7 | §4 현행 Workflow에 분기만 이식·생산자와 슬롯·Work 문서의 범위, §5.2 기존 그룹 사례 비교 |
| F8 / F9 / F10 | §5.3 승인 본문·원격 revision 복구, §6 셋업 버전과 새 빌드 수락 기준 |
| F11 / F12 | §4의 Recovery r0015 §2 출처와 아래 아키텍처 blob을 설계 GPT가 직접 확인 |
| Q1 추가 | §3 같은 run 충돌 및 별도 run 계보, §6 수락 기준 |

- 통합 아키텍처 r0006의 CoWork 정본과 L1Work 인계본은 Git blob `b61e19eeac06d524c627657ff63c9a081e037686`으로 일치했다. R1 리뷰어는 지정 HTML 절과 연동 r0002를 읽었으며 셋업 r0011 §8은 G0~G4 표까지만 확인했다. 공개 후보 코드 대조는 설계 GPT의 정적 확인이다. [통합 아키텍처 r0006](CoWork_L1_Integrated_Architecture_20261125_KST.html)
- 정적 대조에 사용한 공개 후보 SHA-256은 Issue Analyzer v0.11.50 `76f5a233f050674132a5ed095fabbbe8265d64cab7f74d8149a413119de6ef03`, Workflow v1.6.76 `acde3660b41419cf52c26e5f086220df328d044fc7e2ffc22ffd86042065bb37`, Recovery Workflow v1.6.75 `d13259cd0c9359dee2cddcb1c622fce5d98b663f9bc6eaea48c8a1c3b46b9ce4`, Kernel v0.7.47 `5c1f73a09b2cd8c4ec93134f387ed7f80cec799b534f2d044978b66e6c38b20c`이다.
- 기존 설계 r0001은 R1의 고정 입력 ZIP에 보존한다. r0002의 사내 조회·구현·등록·그룹 게시·Windows/Linux 운영 왕복 및 독립 리뷰는 `NOT_RUN`이다. [r0001 고정 리뷰 입력](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/0c1a8eefe4b1765ab4f532feadd793edae8b7b03/collab/packages/l1_issue_recovery_knowledge_workflow_design_r0001_1211_REVIEW_INPUT.zip)
