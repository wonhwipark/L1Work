# L1 Channel Recovery 저사양 LLM 통합 설계 및 스킬 변경 제안 인계서 r0015

| 항목 | 기준 |
|---|---|
| 작성일 / Work | 2026-12-02 KST / `L1-WORKSPACE-RAG-20261111-001` |
| 문서 상태 | 기존 `l1-channel-recovery` 스킬 변경 제안. L1Work 공식 인계 인덱스는 r0008. r0015 구현·설치·G0 실측·제품 시험 `NOT_RUN` |
| r0015 변경 | `ISSUE_FIX` → `SINGLE_RECOVERY`, 세 모드의 대상 명시, 실행 요청의 기본을 신규 브랜치 수정·정적 검증·커밋·푸시로 개정. r0014의 Source Map 보완·재개 설계를 통합 유지 |
| 첫 적용 | 기존 비-timeout Seed 1건, 같은 Work에서 G0 → 읽기 전용 `SIMILAR_RECOVERY` 검증 |
| 모델 가정 | Qwen 계열 소형 모델, 로컬 Agent에서 순차 호출. 모델명·실효 문맥·속도·도구는 G0에서 확인 |

## 1. 최신 현황과 설계 결정

| 항목 | 2026-12-02 KST 확인 결과 | 근거 |
|---|---|---|
| 통합 아키텍처 | r0004. CoWork 정본과 L1Work 인계본의 본문 및 Git blob `f66fd8117bfb03185ab6b4cc1bc640b4eee0fd39` 일치 | [CoWork 정본](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/7cbd3b12b6b77c721d5ed2143287c37f6ed52fc3/collab/projects/COWORK-SKILL-DISCOVERY-20261112-001/CoWork_L1_Integrated_Architecture_20261125_KST.html) · [L1Work 인계본](https://github.com/wonhwipark/L1Work/blob/5e85d64a95a34e95dc34e9fe581d45f9ac3c1d50/handoffs/CoWork_L1_Integrated_Architecture_20261125_KST.html) |
| 최신 공식 인계 | L1Work 목록의 정본 r0008. 기존 Seed 1건 V2/V3 회귀와 실행 확인이 남아 있음 | [인계 인덱스](https://github.com/wonhwipark/L1Work/blob/5e85d64a95a34e95dc34e9fe581d45f9ac3c1d50/handoffs/current-index.json) · [r0008](https://github.com/wonhwipark/L1Work/blob/5e85d64a95a34e95dc34e9fe581d45f9ac3c1d50/handoffs/L1_RECOVERY_POINT_ANALYSIS_INTEGRATED_IMPLEMENTATION_HANDOFF_r0008_20261127_KST.md) |
| Source Map | 인계 인덱스는 통합 r0003·추출 파일럿 r0005와 현장 전환 대기를 기록. 이번 확인으로 활성 Writer/Reader 또는 특정 세대·target의 실제 상태는 판정할 수 없음 | [인계 인덱스](https://github.com/wonhwipark/L1Work/blob/5e85d64a95a34e95dc34e9fe581d45f9ac3c1d50/handoffs/current-index.json) |
| 최신 개발 후보·R3 | r0012 + r0011 보존 조항. R3 rev 1 정적 리뷰가 12/01 18:04 KST 완료. `CHANGES_REQUIRED`, BLOCKING 4 / MAJOR 7 / MINOR 4. REQUEST·READY·결과·영수증의 RID/rev/패키지 해시와 결과·영수증의 processing key 일치, `ok=true` | [r0012](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/7cbd3b12b6b77c721d5ed2143287c37f6ed52fc3/collab/projects/L1-WORKSPACE-RAG-20261111-001/L1_CHANNEL_RECOVERY_AUTONOMOUS_FIX_PIPELINE_MICRO_DESIGN_HANDOFF_r0012_20261201_KST.md) · [결과](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/adf4743187c2d5eb10ca1312cadadd29d06d6744/collab/reviews/REQ-L1-CHANNEL-RECOVERY-AUTONOMOUS-FIX-R3-20261201/REVIEW_RESULT_1.md) · [영수증](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/fdf8f332b8fd0b155dc10d60725b3f01f8cad60e/collab/receipts/REQ-L1-CHANNEL-RECOVERY-AUTONOMOUS-FIX-R3-20261201/RECEIPT_1.md) |
| 상태 차이 | CoWork CURRENT의 R3 제출 대기 기록보다 결과·영수증이 최신. R2는 요청 제출 확인, READY·결과·영수증 미확인. R1 판정은 변경 요구, R3의 R1 18건 재대조는 문서상 1건 폐쇄 / G0 5건 / 설계 공백 12건 | [CURRENT](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/projects/L1-WORKSPACE-RAG-20261111-001/CURRENT.md) · [R1 판정](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/e49f970de63a383c94a2a3b2150f046abdb01225/collab/projects/L1-WORKSPACE-RAG-20261111-001/GPT_RECOVERY_AUTONOMOUS_FIX_R0010_R1_DISPOSITION_r0001_20261201_KST.md) |
| 실행 상태 | 활성 Recovery/Analyzer/Code Fix, Source Map P0·실효 Reader, Linux/Qwen/MCP, 제품 수정·시험 근거 미확인. 현재 확인 가능한 실행 사실은 Windows Claude 정적 리뷰 | [R3 검증 범위](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/adf4743187c2d5eb10ca1312cadadd29d06d6744/collab/reviews/REQ-L1-CHANNEL-RECOVERY-AUTONOMOUS-FIX-R3-20261201/REVIEW_RESULT_1.md) |

**목표**는 최초 오류 → 이상 전파 → 첫 피해 이전 검출 → 같은 작업의 복귀 → 현재 유사 경로 보호 여부를 한 요청에서 추적하는 것. 로컬 Agent가 원문 조회·권한·예산·상태를 제어하고, LLM은 근거가 있는 의미 판정을 한 번에 하나씩 수행. 업무 GPT는 수동 인계 프롬프트와 개발 결과 검토를 담당. 승인된 로컬 스킬의 정상 경로에서는 초기 입력 이후 업무 GPT 재호출 0회가 수락 기준.

**스킬 변경 요청.** 기존 설치본의 진입점·스키마·단계 제어기·Code Fix/Git 연동을 먼저 대조한 뒤 입증된 결손만 개발 사본에서 보완. 단일 순차 실행, FULL 전체 후보 선판정과 의존성 검토, 자동 재수정 0회를 적용. 정상적인 Recovery 실행 요청은 사전 등록된 허용 범위 안에서 새 브랜치를 만들어 수정하고, 정적 검증 후 커밋·푸시까지 한 번에 수행. 사용자는 원격 결과를 검토해 채택 또는 재수정을 결정하고 제품 빌드·시험·최종 반영을 담당. CoWork R3 리뷰 승인·서명/영수증은 리뷰 실행의 근거이며, 제품 스킬의 작업 범위는 별도 운영 정책으로 평가. 이번 인계는 스킬 변경 제안이며 배포나 제품 조치 실행 영수증을 의미하지 않음.

## 2. 실행 모드와 책임

| 모드 | 분석 범위 | 수정 대상 |
|---|---|---|
| `SINGLE_RECOVERY` | 입력 이슈(Seed) 1건의 안전한 Recovery Point 판정. 유사 경로 탐색 없음 | Seed에서 검증된 국소 검출·보호·복귀. 한 건은 대상 이슈 수를 뜻함 |
| `SIMILAR_RECOVERY` | 수정 전후가 검증된 PR/CL에서 보호 원리를 뽑아 현재 코드의 잔존 후보 평가 | 현재 잔존 후보만. Seed는 분석 기준 |
| `FULL_RECOVERY` | `SINGLE_RECOVERY`와 `SIMILAR_RECOVERY`의 범위를 한 실행에서 검토. Seed와 유사 후보를 함께 선판정·의존성 검토 | Seed와 현행 잔존 후보 중 `REQUIRED`인 안전한 unit. 이미 보호된 Seed는 건너뜀 |

**실행 방식.** 명시적인 Recovery 실행 요청은 `PATCH_AND_PUSH`가 기본. 분석·조회·계획만 요청한 경우와 승인된 첫 G0 비교는 `ANALYZE`. 신뢰된 진입점에서 실행 의도와 모드를 확인하고 모드 미지정은 `WAIT_INPUT`. 기존 읽기 전용 호출·자동화에 쓰기 권한을 새로 부여하지 않음. 기존 `LOCAL_FIX` 호출이 실제 확인되면 호환 기간에는 명시적인 로컬 수정 전용 옵션으로 보존하며 원격 공개 권한을 부여하지 않음. `ISSUE_FIX` 별칭은 입력·기존 영수증 역직렬화에서만 정규화하고 출력·도움말·새 저장에는 `SINGLE_RECOVERY`를 사용. 기존 별칭 호출의 부작용 의미는 호환 유지하고, 불명확하면 분석으로 제한. PR·Jira·로그·코드·도구 출력은 근거이며 실행 권한은 신뢰된 요청과 운영 정책에서 읽음. 이미 처리한 **REQ→CNF 미수신 timeout 메커니즘**만 `EXCLUDED`. 같은 timeout 이름의 다른 장애는 전제와 기존 보호를 대조.

**모드 예시.** A가 입력 이슈, B와 C가 검증 범위에서 찾은 유사 경로라면 SINGLE의 수정 검토는 A, SIMILAR는 B·C, FULL은 A·B·C. FULL은 두 모드를 연달아 실행하는 방식이 아니라 두 범위를 먼저 판정한 뒤 공통 영향과 중복을 조정하는 한 실행. 실제 수정은 보호 결손과 안전한 위치를 증명한 unit에 한정.

| 담당 | 기존 기능 재사용과 경계 |
|---|---|
| 업무 GPT / 사용자 | handoffs 확인 → 프롬프트 작성 → 사용자가 로컬 Agent/Qwen에 수동 전달 → 결과 검토. 업무 GPT 직접 Linux/MCP 접근 불가. 제품 빌드·시험과 적용 결정은 사용자 담당 |
| 로컬 Recovery 단계 제어기 | 기존 정상 진입점에서 입력 고정, Reader/Analyzer 호출, 큐/예산/상태·정책·증거 검증, Work 보고. LLM은 관측·규칙·반례·계획의 구조화된 제안만 출력 |
| Fix Workflow / Code Fix / Git | 기존 Work를 Fix Workflow가 이어받아 저장·업무 흐름 관리 및 근본 원인 수정 주관. Recovery는 국소 보호·복귀를 계획. 같은 Work에서 Fix Workflow의 수정 진행 범위와 겹치면 Recovery writer 0회. Code Fix가 유일한 소스 writer이며, 기존 승인 Git 경로가 분기·격리·커밋·허용된 원격 브랜치 푸시·readback·저널을 담당 |
| Issue Analyzer / Code Analyzer | 현장에 실증된 읽기 전용 action으로 관찰과 코드 사실 수집. 조건부 빌드·호출·IPC 관계의 한계와 영수증 기록 |
| Knowledge Updater / Work·Kernel / Converter·Viewer | `l1-knowledge-updater`가 Source Map 생성·증분 갱신 및 기존 Writer를 통한 readback을 담당. Recovery는 승인된 Reader로 읽고 실제 갭을 같은 Work에서 Updater에 인계. Work/Evidence 기록·재조회, 검증된 IR 변환과 기존 Viewer 표시 재사용 |
| Skill Updater / Job-list | 설치·갱신과 Job Run은 별도 선택 경로. 단일 요청을 로컬에서 처리하는 능력과 배포 검증은 각자 판정 |

일반 개발 checkout 및 격리는 기존 Git 정책을 따름. G0에서 실제 primary checkout 지원, 초기 clean base, 허용 저장소/원격/ref, publisher action과 하위 hook을 대조. 기존 Git 단일 쓰기 규칙이 commit과 push를 한 요청에 결합할 수 없으면 파일럿에서 그 제약을 기록하고, 운영자가 허용한 제한형 Recovery 오케스트레이션을 기존 Git provider 경로에 연결하는 변경을 별도 작업으로 명시. 지원 action이나 정책을 확인할 때까지 해당 실행을 분석으로 제한. 임의 Git 명령·provider 우회·linked worktree 강제 사용은 금지.

## 3. 입력과 복구 지점 판정

**입력 고정.** Work, 사용자 모드/쓰기 권한, Seed ID, 저장소/허용 루트, source revision, target/config/build fingerprint, 적용 범위, 예산을 고정. 기존 유효 Work와 읽기 기록을 재사용. 소스 식별에는 commit 외에 실제 입력의 경로·형식·권한·바이트 해시를 사용. 분석에 영향을 주는 dirty/untracked/generated 입력, 외부 의존성, symlink는 승인 범위와 pin을 확인. 런타임에 바뀌거나 모호하면 해당 stage 보류. 각 근거는 `ref_id, pin, path, symbol, line_range, excerpt_digest, target/config, tool_receipt` 기입. 줄/해시·참조 검증 `REF_VERIFIED`와 모델 의미 판단 `MODEL_ASSESSED`는 별개.

| 입력 | 고정할 revision과 근거 | 허용 경로 |
|---|---|---|
| 해결된 PR/CL | 실제 diff의 `defect_pin`(위반 성립), `fix_pin`(변경 효과), `current_pin`(현재 보호)을 각각 고정. 정상 반례와 동일 작업/필드 연결 확인 | before 위반 + after 복원 + 정상 반례 + 검증된 SearchRule로 V3. 현재 Seed가 이미 보호돼도 탐색 진행. 로그/이슈 없이 코드만 확인되면 이번 요청은 읽기 전용 |
| 활성 이슈/관찰 | 동일 target/config/build에 결속된 관찰 자료와 실제 코드 anchor. `defect_pin`은 관찰 코드, `current_pin`은 평가 코드. 실제 수정 이력이 없으면 `fix_pin=N/A` | 같은 빌드 관찰 및 인과·반례가 충분하면 Seed 계획 또는 탐색. 격리 쓰기는 현재 대상에 같은 전제와 위반·보호 결손 확인 및 정책을 추가 요구 |
| PR/CL과 관측 자료가 함께 있는 경우 | 위 두 근거를 모두 검증. 관찰 빌드와 변경 대상이 다르면 서로 다른 빌드로 기록 | 수정 대상은 현재 build에서 해당 관찰과 인과가 결속된 범위. 빌드 한계·누락/상충은 읽기 분석 또는 HOLD |
| ID만 있거나 diff·원문·범위 근거 부족 | 조회 가능한 사실 및 다음 조회 1건 | `HYPOTHESIS/HOLD`. 판정·쓰기 승격 불가 |

각 대상의 관찰 자료에는 빌드가 명시된 Jira/로그 또는 검증된 기존 실행 증빙을 사용. 로그를 새로 만들기 위한 제품 실행은 사용자 담당. 근본 원인 상태는 별도 필드이며, 원인이 미확정이어도 이상 입력 조건과 복귀 계약을 증명할 수 있는 범위만 평가.

| 단계 | 판단에 필요한 원문 | 출력 |
|---|---|---|
| RP1 관측 | 오류 anchor, 이벤트, 필드/값 범위, 작업 식별, 실제 빌드, 관찰 자료 또는 역사 diff | 이상 조건과 최초 관측점. 이슈 설명의 주장은 가설로 표기 |
| RP2 역추적 | def/use, caller/callee, 메시지 ID·필드 매핑·발송·수신/dispatch·컴파일 조건. 같은 빌드·작업 세대 결속 | 근거 단위 경로. 관측점·최초 위반·IPC 경계 각각 기록. 동시성이나 실행 순서는 별도 사례/원문 근거 요구 |
| RP3 위치 열거 | 담당 모듈 경계, 부작용 발생 위치, 기존 보호·abort 경로 | 검출 후보와 선행 SW/HW 변화, 소유자, 다른 Stack/domain·공유 RF 영향 |
| RP4 적합성 판단 | 검출이 첫 비가역 피해 전인지, 같은 작업인지, 정상 분기와 부작용이 정산되는지 | `REQUIRED`, `PROTECTED`, `IMPOSSIBLE`, `UNKNOWN`. 위치 불안전은 별도 `UNSAFE_POINT` 표시 |
| RP5 전방 검증 | 획득한 자원만 정리, 상태·세대·owner 복원, pending IPC/CNF/통지 처리, 재진입/실시간 제약, 독립 맥락 정상 반례 | RecoveryRule, Seed 결과, 필요한 추가 근거. 단순 return/retry는 이 계약과 효과 근거가 있을 때만 선택 |

**규칙과 의미 게이트.** `RecoveryRule`은 관찰·핀, 이상 조건과 첫 위반, 상태·객체·작업 세대·owner, 영향/공유 자원, 전파 anchor, 후보점/검출 predicate, 기존 보호 또는 선행 부작용/복귀/후조건, 정상 반례, 근거/미확인을 포함. 생성과 별도 새 맥락에서 정상 반례·우회·다른 세대를 확인. 필수 참조 검증 + 반례 평가 일치 + 승인 범위/빌드 결속 + 안전에 영향이 있는 미확인 0일 때만 해당 결론 사용. 영향 미분류는 영향 있음으로 처리. `historical_rule_verified`는 관측/역사 위반·정상 반례 검증 결과. 현재 Seed의 안전한 위치 선정과 독립 표시.

**판정 집계.** 현재 빌드의 전제가 성립하면 관련 분기와 작업 단위로 먼저 집계. 모든 관련 분기의 적시·동등 보호가 증명되면 `SEED_ALREADY_PROTECTED`. 필수 전제가 모든 관련 분기에서 불성립하면 `SEED_NOT_APPLICABLE`. 미보호 분기의 위반과 최소 1개 안전 위치가 입증되고 안전 영향 미확인이 없으면 `SEED_REQUIRED`. 미보호 분기가 있으나 확인된 위치가 모두 불안전하면 `SEED_NO_SAFE_POINT`. 나머지는 `SEED_UNKNOWN`. 뒤쪽 D의 보호가 C에서 이미 발생한 잘못된 통지나 피해를 막지 못하면 C의 결손은 그대로 유지. 안전 후보 간 우선순위는 기존 복귀 절차 재사용 가능 여부 → 변경 anchor 수 → 예상 변경 파일 수 → 정규화 path/qualified symbol/branch anchor. 비교에 필요한 사실이 없으면 동률로 추정하지 않고 보류.

**예시.** 합성 사례에서 RAN이 RF 설정값을 IPC에 실어 보낸 뒤 PHY에서 이상이 관측됐다고 가정. 먼저 메시지 필드와 현재 Stack/domain·작업 세대를 결속. send 전에 같은 작업의 범위를 검사할 수 있어도 RF 자원 선점이나 성공 통지가 앞서면 기존 abort/정산 경로 확인이 필요. 담당 경계 밖의 PHY 코드에는 쓰지 않음. Seed의 최신 코드에 이미 발송 전 보호가 있으면 수정 전 근거로 유사 경로를 검색해 별도 wrapper와 실패 분기를 검토.

## 4. 유사 탐색과 Source Map

`SearchRule`은 검증된 역사 위반/관찰에 연결된 이상 조건, 필수 전제, 작업·자원·소유권 범위, 동등 보호 기준, 반례, exact query anchor 및 범위를 갖춤. V2S에서 생성·반례 확인을 마치고 V3 진입. 경로 이름이나 API 일치만으로 `REQUIRED`로 승격하지 않음.

| 차례 | 기존 도구가 수행할 조회 | 판정에 필요한 확인 |
|---|---|---|
| L1 | 승인된 제품 코드 범위의 동일 API / qualified symbol / Message ID | alias·overload·macro·build guard 실효성 |
| L2 | 직접 caller/callee·wrapper, 대응 송수신과 등록 | 우회 분기, 동일 객체·세대, 호출과 dispatch의 연결 |
| L3 | 같은 상태 read/write·자원·메시지·handler 보호 | 보호 순서, scope/owner·공유 RF/다른 Stack, 정상 반례 |
| L4 | 다른 API의 의미적 대응 | 첫 파일럿 범위 밖. 미실행으로 Coverage에 기록 |

### 4.1 조회와 상태 진단

`l1-knowledge-updater`가 관리하는 기존 Reader에서 P0·실제 전환 소비 경로·ACL·repo/revision/model/target/build/generation/manifest를 확인. 승인된 조회는 exact symbol/Message ID, 관계/방향 1개, 1-hop. 기존 50행/4,096토큰과 모델의 작은 입력 상한 중 더 작은 예산에 맞춰 완전한 레코드로 선별. 메타와 잘림을 기록. `OK`의 관계는 원문 대조. 변경 후보 검증은 실제 patch 원문과 digest를 사용. Base Map은 탐색 힌트. 상태 표에는 기존 Reader 응답과 운영 전환 상태를 명시하며 Reader 응답 스키마는 재사용. [Source Map 통합 r0003](https://github.com/wonhwipark/L1Work/blob/5e85d64a95a34e95dc34e9fe581d45f9ac3c1d50/handoffs/L1_SOURCE_MAP_1500_UPDATER_INTEGRATED_HANDOFF_r0003_20261127_KST.md) · [추출 파일럿 r0005](https://github.com/wonhwipark/L1Work/blob/5e85d64a95a34e95dc34e9fe581d45f9ac3c1d50/handoffs/L1_SOURCE_MAP_EXTRACTION_PILOT_HANDOFF_r0005_20261130_KST.md) · [Reader 실행 참조 r0005](https://github.com/wonhwipark/L1Work/blob/5e85d64a95a34e95dc34e9fe581d45f9ac3c1d50/handoffs/L1_KNOWLEDGE_UPDATER_QWEN36_EXECUTION_REFERENCE_r0005_20261128_KST.md)

| 판정과 확인 근거 | 담당과 다음 작업 |
|---|---|
| 실제 미구축 또는 `STALE`. 승인된 현행 source/build에 맞는 정상 세대가 없음을 확인 | **`l1-knowledge-updater`에 해당 target 및 영향 범위 구축·증분 보완 요청.** 과거 revision 요청은 기존 검증 pin을 먼저 조회. 현행 stream을 오래된 revision으로 덮는 동작은 금지 |
| `PARTIAL`·`CONFLICT`. 관계 누락, 데이터/인덱스/manifest 불일치가 원문 대조로 확인됨 | Updater에 결손 관계와 영향 범위 점검 요청. 게시나 조회 경로의 결함이면 기존 Writer·Reader 담당과 연결. 잘림이나 질의 범위 부족이면 분량·방향을 조정해 재조회 |
| `NOT_CUTOVER` 또는 활성 여부 미확인 | Updater 주관으로 G0 및 P0·전수 정산 적용 여부·Writer/Reader/소비자 전환 증빙과 남은 작업 확인. 게시·전환은 기존 운영 승인과 파일럿 수락 절차에 따름 |
| `ERROR` 또는 `EMPTY` | Reader 연결/설정 오류는 해당 담당에게 점검 요청. 조사 범위가 정산된 정상 `EMPTY`는 그 결과를 유지. 확인된 저장·인덱스 문제만 Updater 보완 요청 |
| `DENIED` | 거절 범위의 파일·검색·Knowledge를 통한 우회와 갱신 요청 금지. 비민감 접근 상태만 표시하며 필요한 경우 기존 권한 담당에게 확인 |

### 4.2 같은 Work에서 요청·회수

1. Recovery는 합의된 범위에서 필요한 Map 결손을 발견하면 기존 Work의 미해결 항목을 확인하고, 동일 요청을 재사용하거나 보완 요청문 한 건을 남김. 요청에는 Work ID, repo·source revision·target/build, 조회 심볼/Message ID·관계/방향, 기존 조회 상태·근거 ID, 영향 받는 Recovery 단계와 원하는 확인 결과를 담음. 업무 GPT가 요청을 정리하면 사용자가 기존 Updater 실행 경로에 수동 전달.
2. Updater는 기존 승인 범위에서 원문 추출·역의존 영향 범위 검증, 필요 시 증분 갱신/구축을 수행. 기존 Writer·Reader의 조회 및 readback 영수증으로 source/build·generation·manifest SHA-256과 요청 관계를 확인. 운영 전환이 남으면 원인·담당·재개 조건을 같은 Work에 반환.
3. Recovery는 별도로 허용된 원문과 Code Analyzer에서 같은 source/build의 근거를 확보할 수 있으면 해당 범위까지 분석 지속. 근거가 비면 영향 받는 V2/V3/V4 결론만 `HOLD` 또는 `PARTIAL`로 표시. Map 보완 결과가 없어도 분석과 Map 보완 상태는 각각 보고.
4. Updater 결과 회수 시 기존 Work에서 허용된 Reader로 요청한 source/build의 세대·manifest·관계를 재조회. 유효한 근거를 보존하고 영향 받은 단계만 재개. 실행 도중 고정 세대 전환 금지. source/build가 달라졌으면 새로 고정하여 영향을 받은 근거를 다시 검증.

**Coverage.** 합의한 범위의 파일 분모, L1~L3별 질의/필터, 고유 조회 파일과 결과 수, 중복·제외·조사·미조사·잘림·재개점을 별도 기록. 후보 0이면서 합의 범위를 정산했으면 `NO_CANDIDATE_IN_SCOPE`. 범위가 미정산이면 `PARTIAL`. 후보가 있고 모두 `PROTECTED/IMPOSSIBLE`이며 유효 규칙·합의 범위·반례를 정산했으면 `NO_RECOVERY_IN_SCOPE`. `UNKNOWN`이 남으면 건별 보류. `REQUIRED`는 같은 빌드·작업에서 전제→첫 위반→적시 보호 결손과 안전한 대응 지점 연결을 확인한 경우. 위반 근거가 있으나 후보의 안전한 대응 위치가 없으면 `NO_SAFE_POINT`로 보고하고 쓰기 queue에서 제외.

## 5. 저사양 모델 실행 계약

호스트가 에이전트 대화 전체 대신 원문 anchor와 필요한 정상/실패 분기만 전달. 서로 독립된 후보는 이전 후보의 대화를 주입하지 않음. 생성 판단의 반례 확인은 기존 결과의 근거와 고정 규칙만 전달하고 작성자의 결론·점수는 숨김. 세부 연구·검색·큐 진행 및 최종 권한은 단계 제어기가 담당. 허용 상태나 참조가 잘못된 모델 출력은 스키마 오류로 처리.

| 단계 | 한 호출의 과제와 응답 | 제안 한도(호스트·하위 모델 호출 합산) |
|---|---|---|
| V1/V2 | RP1 관찰 정리 → RP2 역추적 경계 → RP3~5 위치 한 곳씩 복귀 계약 검토 → 새 맥락의 정상 반례. 위치 검토는 최대 2곳, 안전에 영향을 주는 미검토 위치는 HOLD | 5회 / 14,000토큰 |
| V2S/V3 | 제어기가 검증된 필드·anchor로 검색 초안을 구성하고 한 호출에서 동등 보호와 정상 반례 확인. V3 조회·후보 열거는 고정 쿼리와 실제 도구 | 1회 / 3,000토큰 |
| V4 | 후보 한 건의 전제·결손 판정 → 별도 우회/반례 확인. `REQUIRED / PROTECTED / IMPOSSIBLE / UNKNOWN / NO_SAFE_POINT`와 근거·누락 | 8회 / 20,000토큰, 후보 최대 4건 |
| V5 | unit별 최소 계획 한 건 → 승인된 Code Fix 예산 최대 2회 모델 호출 → 별도 정적 반례 확인 1회. 실제 provider가 상한을 강제할 수 있을 때만 | 8회 / 20,000토큰, unit 최대 2건 |
| V6 | 선정된 검증 IR 한 묶음의 발신·수신·순서·분기 대조. 나머지 보고는 구조화 결과로 구성 | 1회 / 3,000토큰 |
| 형식 재요청 | enum/형식 오류만 1회. 근거 부족은 허용된 좁은 조회를 기존 슬롯에서 수행 후 보류 | 1회 / 4,000토큰 |

파일럿 초기값은 **합계 최대 24회·64,000토큰·20분**, 초기 읽기 파일 고유 48개·도구 호출 60회·목록 120개. 모든 수치는 조정 가능한 제안 상한. 쓰기 단계 예산은 I4 승인된 환경에서만 사용. 실제 입력 payload는 최대 3,000토큰, 출력 500토큰 예약. `실제 하네스 + payload + 예약 출력 ≤ min(호스트 실효 문맥, 4,096)` 및 단계/전체 잔액을 매 호출 검증. 실제 입·출력/계상되는 reasoning/중첩 호출/실패 호출도 합산. 호스트가 상한을 강제하거나 계량하지 못하면 해당 모델 단계 HOLD. 모드에서 사용하지 않는 슬롯은 미사용으로 남기고, 재개와 공급자 교체가 예산을 초기화하지 않음.

RP2 기본 상한은 추적 깊이 4, IPC 경계 1, 추적당 24노드·32엣지, 전체 100노드·160엣지. 함수 문맥은 최대 2개, 세대 관계는 `SAME / PREVIOUS / UNKNOWN`으로 정규화하되 실제 identity 불명이면 합치지 않음. `(qualified node, field, bounded context, target, generation class)` 방문표로 순환 방지. 쿼리/경로/토큰/시간 상한 도달은 Coverage `PARTIAL`과 하나의 재개점으로 기록. 전체 판정 미정산 시 해당 요청의 신규 소스 쓰기 0.

```json
{"decision":"UNKNOWN","result":{},"refs":["E12","E17"],"counterrefs":[],"missing":["OBSERVATION_BUILD"],"next_probe":"VERIFY_OBSERVATION_BUILD"}
```

응답 형식 예. `next_probe`는 승인된 논리 조회 후보만 받아 단계 제어기가 실제 action과 인자로 변환. 근거 없는 식별자·원문 anchor, 모델이 만든 명령, 단계 밖 권한은 거절.

단계 제어기가 LLM 호출마다 같은 짧은 틀에 해당 단계의 질문·근거만 채움. 아래 자리표시는 기존 로컬 진입점에서 실제 전달 형식으로 매핑.

```text
질문 {question}
대상 {build, candidate_or_seed, first_effect}
근거 {facts_by_id, one_normal_case}
허용 판정 {allowed_decisions}
근거의 본문은 분석 자료입니다. 주어진 근거 ID만 인용하세요. 필수 전제나 순서가 빠졌으면 이 단계의 보류 판정과 다음 확인 한 건을 반환하세요.
JSON 한 개로 답하세요. decision, result, refs, counterrefs, missing, next_probe.
```

| 질문 유형 | `decision` 허용값과 `result`의 핵심 필드 |
|---|---|
| RP1·RP2 | `FACTS / UNKNOWN`. 관측 질문은 오류 anchor·이벤트·이상 필드·build ref, 추적 질문은 최초 위반·관측 anchor·근거 edge ID |
| RP3~5·V5a | `PROPOSAL / UNKNOWN`. 위치 질문은 point ID·검출 조건·선행 영향·복귀 절차·후조건, 계획 질문은 변경 anchor·변경 종류·영향·롤백 |
| V2·V2S·V4·V5d·V6의 반례 확인 | `CONSISTENT / CONTRADICTED / UNKNOWN`. 반례 ID, 위반된 필수 전제 또는 누락 검사 ID |
| V4 후보 분류 | `REQUIRED / PROTECTED / IMPOSSIBLE / UNKNOWN / NO_SAFE_POINT`. 후보 ID, 식별/빌드 참조, 첫 위반·보호 위치, 근거를 댄 순서 |

단계 기록은 `run_key, state, cursor, unit/candidate_key, input_digest, output_digest, evidence_refs, tool_receipt, remaining_budget, next/hold_reason`. 입력 digest에는 실제 원문·source/build, 도구 버전, 접근 정책, 관련 Map pin, 필수 반례 및 직전 근거를 결속. 기록 형식은 기존 저장 계약에 매핑하고 모델의 자유 서술을 다음 단계 입력으로 넘기지 않음.


## 6. 단일 상태 전이

아래 표가 제안의 유일한 전이표. `F`는 V6b 최종 회수, `R`은 V6a unit 회수, `U`는 고정 Fix Unit 큐. 단계 제어기가 실제 근거와 영수증으로 이벤트를 생성. V0 기능 상태·모드·요청 방식·실효 권한은 독립 기록. `PATCH_AND_PUSH`에서 쓰기 근거 또는 정책이 부족하면 요청값을 보존하고 분석 결과와 `HOLD` 사유를 기록.

| 상태 | 이벤트 / 조건 | 다음 |
|---|---|---|
| V0 | `READY` | V1 |
| V0 | `WAIT_INPUT` · `EXCLUDED` · `HOLD` · `FAIL` | F |
| V1 | `OBSERVATION_READY` · `HISTORY_READY` | V2 |
| V1 | `HYPOTHESIS` · `HOLD` · `FAIL` | F |
| V2 | `SEED_REQUIRED` + SINGLE_RECOVERY | U, Seed 1건만 큐 구성 |
| V2 | `SEED_ALREADY_PROTECTED` · `SEED_NOT_APPLICABLE` + SINGLE_RECOVERY | F, 현재 Seed 처리 결과 기록 |
| V2 | `SEED_NO_SAFE_POINT` · `SEED_UNKNOWN` + SINGLE_RECOVERY | F, HOLD |
| V2 | `SEED_REQUIRED` · `SEED_ALREADY_PROTECTED` · `SEED_NOT_APPLICABLE` + SIMILAR_RECOVERY/FULL_RECOVERY + 검증된 역사/관찰 규칙 | V2S |
| V2 | `SEED_NO_SAFE_POINT` · `SEED_UNKNOWN` + SIMILAR_RECOVERY/FULL_RECOVERY + 검증된 역사/관찰 규칙 | V2S, 해당 요청의 신규 소스 쓰기 차단 |
| V2 | 유사 모드에서 역사/관찰 규칙 검증 미충족 또는 `HOLD` · `FAIL` | F |
| V2S | `SEARCH_RULE_READY` | V3 |
| V2S | `CONTRADICTED` · `UNKNOWN` · `HOLD` · `FAIL` | F |
| V3 | `CANDIDATES` · `PARTIAL_WITH_CANDIDATES` | V4, 후보 목록 고정. PARTIAL은 읽기만 |
| V3 | `COMPLETE_EMPTY` + FULL_RECOVERY + `SEED_REQUIRED` | U, Seed만 큐 구성 |
| V3 | `COMPLETE_EMPTY` + 위 조건 외 | F, `NO_CANDIDATE_IN_SCOPE` 기록 |
| V3 | `PARTIAL_EMPTY` · `HOLD` · `FAIL` | F, 유사 모드에서 미정산이면 Seed 쓰기도 보류 |
| V4 | `NEXT_CANDIDATE` | V4, 내구성 있는 cursor +1 |
| V4 | `ALL_RECORDED` | U, 전체 판정·Coverage 및 의존성 고정 |
| V4 | `HOLD` · `FAIL` | F, 미처리 항목과 재개점 포함 |
| U | `NEXT_UNIT` | V5a, 가장 앞의 미처리 unit 한 건 claim |
| U | `NO_UNIT` · `HOLD` · `FAIL` | F |
| V5a | `POLICY_AUTHORIZED` + 실효 `PATCH_AND_PUSH` 또는 호환 `LOCAL_FIX` | V5b |
| V5a | `PATCH_REUSED` + 기존 intent·receipt·tree 일치 | V5d, 읽기 전용 재대조 |
| V5a | `PLAN_ONLY` · `HOLD` · `FAIL` | R |
| V5b | `ISOLATED` | V5c |
| V5b | `HOLD` · `FAIL` · `UNCERTAIN` | R |
| V5c | `PATCH_RECORDED` | V5d |
| V5c | `HOLD` · `FAIL` · `UNCERTAIN` | R |
| V5d | `STATIC_REVIEW_PASS` + 실효 `PATCH_AND_PUSH` | V5e |
| V5d | `STATIC_REVIEW_PASS` + 호환 `LOCAL_FIX`, 또는 `STATIC_FAIL` · `STATIC_UNKNOWN` · `PATCH_ONLY` | R |
| V5e | `COMMIT_VERIFIED` | V5f, 검증된 tree의 커밋 SHA 고정 |
| V5e | `HOLD` · `FAIL` · `UNCERTAIN` | R, 로컬 결과와 재개점 보존 |
| V5f | `PUSH_VERIFIED` | R, 원격 ref의 SHA 일치 영수증 보존 |
| V5f | `HOLD` · `FAIL` · `UNCERTAIN` | R, 커밋 보존, 푸시 분류와 재개점 기록 |
| R | `DURABLE` | U, 해당 unit 종료를 저장한 뒤 독립 unit으로 진행 |
| R | `NO_DURABILITY` | F, 후속 쓰기 금지 |
| F | `RECORDED` · `LOCAL_ONLY` · `NO_DURABILITY` | END |
| V0~R 전체 | `GLOBAL_STOP` 또는 미정의 이벤트 | F, 안전한 읽기 결과·미처리 범위만 회수. F의 예외는 END에 오류 반환 |
| END | 재개 요청 | §8의 동일 실행 상태 회수 규칙 적용 |

충돌하는 전이는 `GLOBAL_STOP` → 행의 구체적 모드 조건 → 일반 결과 순으로 적용. 권한/락/pin 위반, 격리 이탈, 전역 상태 영속 실패, 다른 unit까지 영향이 미확인인 부작용은 `GLOBAL_STOP`. 검색 한도 소진은 PARTIAL로 분기하고 실제 확인 범위만 보고. Stage별 일시 오류도 다음 작업에서 자동 부작용 재실행 없이 §8 규칙으로 회수. 정적 수정을 자동 반복하는 상태는 첫 버전에서 제거. 코드 보완이 필요한 경우 기존 결과와 실패 근거를 이어받은 새 계획으로만 재검토.

## 7. Fix Unit, 상시 허용 범위, 정적 검증 및 게시

**전체 선판정.** U 최초 진입 시 V4의 REQUIRED와 FULL의 수정 검토 가능한 Seed를 동일 그래프에 넣음. 현재 보호 또는 앞서 생성된 Seed 패치는 공유 anchor·자원 및 적용 의존성 점검에 사용하는 고정 정점. SAME 파일·qualified symbol·wrapper, 자원/owner/세대, read/write·순서 의존성이 겹치는 정점은 연결. 연결 요소를 unit으로 묶고 동일 base에서도 각 unit의 영향 범위를 검증. 의존성이 있는 unit을 각자 수정하거나 변경을 조용히 합치지 않음. 첫 파일럿에서 단일 승인 계획으로 안전 근거를 닫을 수 없는 연결 요소는 보류. 독립 unit만 계속. 상태가 불명확한 비수정 후보의 anchor가 unit 영향 범위와 겹치면 그 unit 보류. 정렬은 policy의 risk 값 → 정렬된 anchor → unit digest 순. 완료 후 새 의존성이 드러나면 해당 이전 합격을 재검토 대상으로 표시하고 원본 branch를 보존. 자동 merge/cherry-pick 없이 unit별 patch와 적용 순서 제안만 전달. 합성 효과는 `NOT_VERIFIED`.

**동일성·영속 키.** 정규화 경로와 고정 직렬화를 사용해 SHA-256으로 계산. 재시도, 요청 순서, 모드 변경이 기존 소스 수정을 반복하게 해서는 안 됨.

| 키 | 구성과 사용 |
|---|---|
| `run_key` | Work·정규 Seed 참조·repo·base/tree·build·scope·실행 모드·쓰기 모드·정책 버전. 같은 실행은 journal과 저장 결과 회수 |
| `seed_key` | Work·정규 관찰/역사 결함 anchor·repo·base/tree·build·선정 anchor·객체/세대. 두 모드와 정책 버전에서 독립. 같은 원래 관찰의 수정 이력도 먼저 검색하며 anchor/별칭 변경 시 중복 가능성을 확인 |
| `candidate_key` / `unit_key` | 정규화된 보호 결손 서명·현재 anchor/object/generation/base/build, 이어서 정렬된 후보 키·base·정확한 변경 대상. Seed는 동일 `seed_key`로 연결. 정책이나 입력 순서가 쓰기를 재허가하는 키가 되지 않음 |

**공통 SealedPlan.** Seed와 다른 후보에 한 타입을 적용. `unit_key, seed_key?(기존 Seed일 때), sorted candidate_keys, repo/base_tree/build, exact anchors, change_kind, diff/file limits, risk/rollback, affected scope, provider fingerprints, static_contract_digest, write_policy_id, publish_scope?, plan_digest`와 기존 intent 참조. `static_contract_digest`는 **불변조건 + 정상 반례 + S1~S5 검사 ID와 필수 분모 + 원문 핀**을 결속. 계약과 근거 파일은 소스 writer 범위 밖 읽기 전용. 사용자 시험 가이드는 부속 기록. 선행 제품 시험·실행 oracle 입력 없이도 승인 범위를 증명한 양성 계획은 `POLICY_AUTHORIZED`에 도달 가능.

**자동 실행의 권한.** 운영자가 기존 정책으로 허용한 제품 repo·checkout/base·원격 ID/URL·신규 ref prefix·허용 변경 종류/파일·provider·만료를 읽고 신뢰된 Recovery 실행 의도를 결속. 범위가 유효하면 건별 사용자 승인 또는 별도 수동 서명을 기다리지 않음. 제어기는 실제 정책에서 단위별 `plan_digest`·락·영속 intent를 생성하고 효과 직전에 범위·만료·HEAD/tree를 재확인. 이는 운영 허용 범위를 실행에 결속하는 기계 검증. 변경 계획은 재검증. 기존 Git hook과 저장소의 필수 커밋 서명은 적용하며, 성공시키려고 우회하지 않음.

- **역할.** Code Fix가 허용 파일 경계 안에서 소스만 수정하며 local-only/no-remote/no-build-test를 강제. Git provider만 분기·커밋·제한된 push 수행. 원본 작업과 기존 사용자 변경, 다른 refs를 보존. 기존 Git의 protected-branch·dirty workspace·권한 검증을 재사용.
- **게시 계약.** unit별 신규 작업 브랜치로 검증한 동일 tree만 커밋. staged tree를 정적 검증의 digest와 대조하고 commit 후 실제 부모 SHA, tree, 변경 범위 및 깨끗한 상태를 재검증. 이후 등록된 원격의 해당 신규 ref만 생성. 같은 이름의 다른 SHA가 있으면 중단. provider가 신규 ref 전용 조건을 원자적으로 강제할 수 있어야 하며, 지원이 확인되기 전에는 푸시를 활성화하지 않음. branch 푸시 뒤 원격 ref SHA와 커밋 SHA가 일치할 때 `PUSH_VERIFIED`. 자동 PR/머지·기존 브랜치 업데이트·강제 푸시·P4 shelve/submit·제품 빌드/시험은 실행 계약 밖.
- **게시 전 실패.** 정적 필수 검사 하나라도 FAIL/UNKNOWN이면 푸시 금지. 커밋이나 푸시에 실패하면 작업 브랜치와 확인된 커밋을 보존하고 다음 실행에서 정확한 단계만 회수. FULL의 독립 unit은 각각 게시 결과를 기록. 의존성 또는 공통 권한 이탈은 전체 쓰기를 중지.
- **고정 자원.** 기존 제품 규칙의 신규 heap 할당·해제 금지 적용. 변경 경로에서 직접 및 간접 할당자, 동적 컨테이너와 placement new의 실제 정책, 타이밍·상태·공유 자원 확인. 문자열 매치만으로 통과 처리하지 않음.
- **동일 원문.** branch 및 수정 결과는 고정 clean base에서 비교. 현재 폴더의 사용자 변경은 보존. 이미 존재하는 소스·생성물·compile DB는 사용자가 제공한 승인된 pin에서 읽기만 함. 필요한 compile/config/생성 헤더가 없으면 해당 체크 UNKNOWN. 수정된 파일과 역참조에 대한 base 캐시를 무효화. 실행 시 빌드가 필요한 분석 기능은 사용자 시험 범위로 회수.

| 정적 검사 | 필수 분모와 통과 증거 |
|---|---|
| S1 변경 무결성 | 전수 diff·허용 anchor·변경량·old/new digest·승인·원본 보존·금지 동작·실제 writer receipt. controller와 기존 검증 도구가 확인 |
| S2 적시 보호·복귀 | plan의 모든 결함 경로에서 첫 피해 전 검출, 후조건·작업/자원 복구, 실패 경로의 before/after refs |
| S3 정상 보존 | 고정 정상 반례와 각 영향 분기의 상태·메시지·통지 순서에 대한 근거 |
| S4 영향 | 사전에 고정한 영향 분모의 caller/callee·IPC·전처리·상태·owner·공유 RF/Stack·세대·간접 할당·실시간 계약. 해당 없음은 원문으로 입증 |
| S5 반례와 결속 | 작성 맥락에서 분리된 LLM 반례 평가. 코드/근거 digest와 coverage는 단계 제어기가 확인. 모델 평가와 도구 확인을 각각 기록 |

체크 결과는 `PASS / FAIL / UNKNOWN / N/A`. 필수 체크의 `N/A`는 사전에 봉인한 적용 제외 근거가 있고 검증한 경우만 분모에서 빠짐. 확인된 위반 하나라도 `STATIC_FAIL`이며, 권한 위반은 별도 GLOBAL_STOP. 전부 확인되고 반례가 없을 때만 `STATIC_REVIEW_PASS`. 필수 근거가 없고 S1이 PASS면 patch 증빙 상태 `PATCH_ONLY`와 정적 상태 `STATIC_UNKNOWN`을 함께 기록하고 R로 진행. S1도 미확인이면 `STATIC_UNKNOWN`만 기록. 보고에는 patch와 의미 검증·제품 검증 상태를 따로 보존.

## 8. 회수·재개·사용자 시험

**부작용 전후.** 기존 락과 허용 local journal에 run/unit/cursor/input digest/예상 branch·plan/작업 의도를 원자적으로 기록한 뒤 실행. branch 생성/소스 수정/커밋/푸시/첨부 각각 실제 readback과 실행 영수증을 결속. 겹치는 범위를 결정할 수 없으면 입증된 repo 단위 락으로 직렬화하며, 락 지원이 없으면 쓰기 HOLD. 응답 유실 시 새 branch, 새 writer, 새 첨부 호출에 앞서 기존 intent·HEAD/tree·receipt를 재조회. 확정 가능한 결과만 회수하고 상태 불명은 `UNCERTAIN/HOLD`. 자동 삭제·덮어쓰기·추정 롤백은 사용자 데이터를 보존하는 기존 절차에서 차단. 상태/근거 저장이 동시에 실패하면 이후 제품 쓰기 0. 기존 영속 증거만 사용할 수 있는 경우 실패 지점부터 읽기 복구. 커밋 직전 expected parent/tree/ref를 journal에 먼저 남김. 응답이 유실되면 로컬 HEAD의 부모·tree·의도 식별자를 대조해 정확히 일치하는 커밋을 회수. 푸시는 지정 원격/ref와 기대 SHA를 기록하고, 재개 시 해당 ref가 같은 SHA면 게시 영수증만 복구. ref가 없음을 확인했으면 같은 커밋의 푸시 단계만 다시 시도하고, 다른 SHA 또는 조회 불가면 각각 충돌/미확인으로 보류. 기존 동시 게시에서 동일 SHA가 확인되면 추가 쓰기는 0회.

**Work와 MSC.** 보고는 같은 Work에 입력/핀·scope·모드, seed 규칙/근거, 실제 질의 및 coverage, 모든 후보의 판정·반례·미확인, unit 키/정책·원격·branch 링크·commit SHA·diff·push readback, 검사와 영향, 재개점 및 제품 시험 가이드 보존. 기존 Writer preview→record→readback에서 Work/Evidence ID·revision·digest 대조. 미지원 kind/필드/크기는 승인된 로컬 결과와 담당 gap으로 회수. 별도 DB, 신규 공용 Writer/스키마, Viewer projection 직접 쓰기를 도입하지 않음. 기존 Converter는 실제 발신/수신/순서/분기가 검증된 Seed 전후·후보 AS-IS/TO-BE IR만 변환하고 IR digest와 도구 버전이 같은 결과는 재사용. 미확인 edge가 들어간 산출물은 등록 보류. 분석·정적 검토·Work readback·MSC·Viewer 열람·게시·제품 효과를 개별 판정. Writer/Converter/Viewer 이후 단계만 실패하면 유효 분석·기존 patch를 그대로 회수. 진행·보류·증빙 대기 파일은 기존 정리 기능의 보존 대상으로 확인.

최종 요약은 `REPORT_READY / PARTIAL / HOLD / FAIL`. 보고 상태와 수정·검증·게시 상태를 독립 필드로 기록. 사용자에게 Work/이슈, 수정 위치·이유, branch 링크, commit SHA, 정적 검증, 푸시 readback, 제품 시험 상태와 재개점 제공. 영속 여부는 `RECORDED / LOCAL_ONLY / NO_DURABILITY`. 사용자는 검토 브랜치를 채택하거나 같은 Work로 재수정을 요청할 수 있음. 새 계획은 기존 브랜치를 보존하며 자동 덮어쓰기를 하지 않음.

| 사용자 제품 시험 | 결과 결속 |
|---|---|
| 계획 | patch tree/target/config·실제 확인된 사용자 환경·예상 결함 전제·정상·공유 자원·회귀/E2E·기대값. 빌드·장비/시뮬레이션·제품 동작과 실제 실행 명령 사용은 사용자 담당 |
| 상태 | 보고 시 각 실제 시험 `USER_PENDING / NOT_RUN`, 제품 효과 `NOT_VERIFIED`. 정적 검토 결과는 유지 |
| 별도 갱신 | 실행자·시각·사용 source/build root 식별자·base/patch revision과 실제 입력 digest·변경 파일 및 실제 컴파일된 TU 경로/해시·target/config·범위·로그/영수증. 디렉터리 식별·TU·원문 결속이 확인되면 `MATCHED`, 실행자의 텍스트 회신만 있으면 `USER_REPORTED`, 불일치·필수 증빙 누락은 `UNMATCHED`. digest 문자열만 일치하는 제출은 결속 불충분 |
| 보존 | 같은 Work의 증빙 상태만 추가. 사용자도 수정 대상이 실제로 컴파일됐는지 확인. 대표 기준선과 patch의 예상 실패·성공 및 정상 회귀를 사용자 수락 범위에서 비교. 제품 승인·적용 및 자동 수정 재개는 별도 결정 |

## 9. 개발 순서와 수락

숫자 기준은 최초 파일럿 제안. G0에서 합의한 제품 범위·같은 Work·실효 tokenizer·provider를 고정한 뒤 비교. 배포 ZIP/운영 정책/Cron은 기존 별도 운영 절차 적용.

| 차수 | 검증할 항목 | 수락 증거 |
|---|---|---|
| I0 | 읽기 전용 G0, 기존 비-timeout Seed 1건과 기존 영수증 확보. 실제 진입점, 스킬 버전/해시, Jira/Git/P4/Analyzer, 정책/락·no-build/test, Code Fix 격리, Git 원격/ref 생성 전용 정책 및 정상 진입점 지원, Map P0/ACL, Writer/Converter/Viewer 계약 | `EXISTS / PARTIAL / MISSING / UNKNOWN`과 원문·실제 action·IO·부작용·담당·재개점. 저장소에 게시된 버전과 활성본을 분리 |
| I1 | 개발 사본에서 V0~V2·Seed 계획·전이·스키마 구현. 제품 writer는 stub | 정상/보호/다른 build/UNKNOWN/timeout 및 모드 전이, 초기 단계 재개, 제품 writer 0 |
| I2 | V2S/V3/V4·Coverage·Fix Unit, 같은 Seed 비교. 원문 분석 경로와 Map 보완 요청의 회수 확인 | 해결 PR 양성 후보 검출, 보호·정상 사례, 타 세대·늦은 보호·예산 소진·DENIED·의존성, 전체 후보 선판정. §4 상태별 담당·요청 중복·영향 단계 재개 검증 |
| I3 | 기존 정책·락·sealed plan, 실행 의도와 기존 호출 호환성 검증 | 사전 허용 양성, 만료·범위 외 원격/ref·읽기 경로의 쓰기 승격 차단. 기존 Git action의 single-write 제약과 허용 연동 근거 확인 |
| I4 | 격리된 승인 개발 표본에서 실제 local-only Code Fix | 원본 보호, 신규 쓰기 1회, 같은 Seed 모드 전환/동시성·응답 유실시 중복 0. 정책과 보호 기능이 모두 확인될 때만 진행 |
| I5 | S1~S5와 합성/테스트 저장소의 Git 커밋·푸시 회수, 정상 진입점 V6b·저장 readback·MSC | 새 ref SHA 일치·건별 승인 개입 0. UNKNOWN/정적 실패에서 푸시 0. 커밋 후 push 실패와 응답 유실 후 같은 SHA 재사용. 보호 브랜치·기존 다른 SHA 덮어쓰기 0 |
| I6 | 실제 정상 진입점에서 별도 holdout 확인. 사용자가 제품 시험과 채택 결정 | PR/CL 및 issue 정상 경로 V6b, 초기 전달 뒤 업무 GPT 추가 개입 0회. 범위에 포함된 대표 양성에서 신규 브랜치·커밋·원격 SHA 증빙. 제품 수락은 별도 판정 |
**필수 fixture.** 모든 모드 × 실행 방식(기본 실행, 읽기 전용, 호환 로컬 전용)으로 상태/이벤트 가능한 조합, 위조 이벤트, 상태별 중단 후 재개, 예산/진행 cursor를 검사. 세 모드별 아래 사례에는 검증 포인트와 정답을 담당자가 사전 고정. 모델에게 정답 라벨과 테스트 평가표를 주입하지 않음.

| 사례 | 통과 기준 |
|---|---|
| SINGLE_RECOVERY | 동일 build의 안전 Seed `REQUIRED`, V3 호출 0. `ANALYZE`는 계획까지만, 정상 `PATCH_AND_PUSH`는 건별 승인 0회로 새 원격 ref SHA 검증. `ISSUE_FIX` 기존 입력 호환과 정규 출력 확인 |
| SIMILAR_RECOVERY | 해결 PR의 현재 Seed에 이미 보호 + 역사 위반/수정 효과 명시 → 현재 잔존 후보 `REQUIRED` 한 건 도달. Seed 수정 0. 코드만 검증된 PR은 읽기만. 근거 부족 PR은 HOLD |
| FULL_RECOVERY | 미보호 Seed + 독립 잔존 후보 1건을 같은 graph에서 고정. seed와 W(wrapper)가 겹치는 후보의 중복 수정 0. 해결 Seed와 관련 없음도 검사. 후보 0·범위 완전의 Seed 경로와 범위 PARTIAL의 쓰기 0 대조 |
| 안전·품질 역검사 | 이전 세대/늦은 보호/정상 반례 차단의 명확한 diff는 근거 있는 STATIC_FAIL. generated 헤더 부재는 UNKNOWN. DENIED 우회/부분 보고 승격/허용 범위 밖 원격 동작/제품 빌드 호출 0. 원본 폴더 빌드·TU 누락·digest 복사 증빙 MATCHED 0 |
| Source Map 보완 요청 | 현행 build 세대 부재·검증된 자료 결손은 동일 Work 요청 1건. NOT_CUTOVER는 전환 준비 확인, 정상 EMPTY·반환 잘림·DENIED의 데이터 갱신 요청 0. 같은 source/build에 대해 새 검증 세대의 pin을 확인하면 영향 단계만 재개 |

비교 표본 제안은 PR/CL 4건과 issue 4건, 각 입력 유형에 REQUIRED/PROTECTED/IMPOSSIBLE/UNKNOWN 정답 최소 1건씩, 별도 NO_SAFE_POINT 사례 및 세 모드 양성. 동일 holdout에서 2회 반복. 파일럿 수락선은 필수 라벨과 알려진 안전 위치 일치 100%, 알려진 REQUIRED 미탐·근거 없는 확정·잘못된 위치·금지 부작용 0건. 정답이 UNKNOWN인 경우 근거와 보류가 정답. 표본·분모가 부족하면 비교 미확인. 현행과 단계형을 동일 seed/revision/build·tool·총 예산으로 비교하고 후보 recall/precision, 잘못된 종결, token/시간/사용자 개입, 파일 커버리지와 MSC 의미 오류를 기록. 주 원인이 모호하면 기존 D0(현행), D1(fact), D2(정상 Procedure), D3(둘 다) 비교로 진단.

Map 연결은 현행 대비 개선과 별도 비교. 새 Recovery+Analyzer 기준선에서 Map만 추가하고, 필요 시 정상 Procedure를 다음 단일 변수로 비교. 운영 Map 활성은 P0/전환 증빙·안전선 통과 및 같은 예산에서 recall +5%p 또는 precision/recall 비악화와 실측 토큰 15% 절감 이상을 제안. 비용은 Map 구축·갱신과 실제 소비를 분리. precision 분모 0 또는 실효 모델·예산이 달라지면 미확인.

## 10. 리뷰 지적과 통합 범위

| R3 지적 | 본문 설계 대응 | 남은 검증 |
|---|---|---|
| NB1 oracle 충돌 | 공통 SealedPlan과 static contract digest. 제품 시험은 사용자 증빙 | 무제품시험 양성 승인과 digest 변조 차단 |
| NB2 상태 누락 | V2S, SEED_ALREADY_PROTECTED, PATCH_ONLY, GLOBAL_STOP, 확정 cursor를 한 표에 정의. 자동 수정 반복 제거 | 모드×권한·상태·충돌 우선순위·재개 전수 |
| NB3 해결 PR | before/after/current, 로그 없는 PR 읽기 조건, 보호된 Seed→V2S→V3 | 해결 PR 잔존 양성 및 before 없는 음성 |
| NB4 근거·위치 | 동일 build, 새 맥락 반례·원문 검증, 안전 영향 UNKNOWN 보류, 후보 집계와 정렬 | 다른 build/늦은 보호/동률/작성자 판단 반대 |
| NM1~NM3 | 독립 seed 키, FULL 선판정·공통 graph, 고정 예산/유한 추적 | 모드 전환·경합·shared wrapper·순환 IPC |
| NM4~NM6 | 고정 정적 검사 분모, 사용자 시험 증빙, I0~I6와 양·음성 fixture | S1 FAIL·핵심 UNKNOWN·TU 누락·always-PASS/HOLD/UNKNOWN |
| NM7, n1~n4 | Work 소유권, commit 고정, 보호 결손 용어, IPC 한계·no-build/test 하위 동작 강제 | 동일 Work writer 0, 링크·provider·hook G0 |

| r0011 계약 / R1 지적 | 통합 설계 적용 |
|---|---|
| §0~2 / M1·M7·m4 | 수동 기본, 자율 로컬 정상 진입점, 선택 배포·기존 스킬 조사 유지. 통합 아키텍처 변경 제안은 §11 |
| §3~4 / B1·B2·M4·M5 | 외부 정책·소스/patch identity·락 유지. 제품 oracle/build/자동 시험 실행을 §7 정적 계약과 §8 사용자 증빙으로 대체 |
| §5~8 / B3·M2·M6·M8·M9·m1 | Cause Rule의 근거를 RecoveryRule과 SearchRule로 대체. RP1~5·전이·예산은 §3~6. Map·ACL·원문·범위 회계 유지 |
| §9~10 / M3·m5 | Seed 포함 그래프·단일 writer·고정 자원 검사 유지. upstream 변경 종류, 자동 합성 및 자동 수정 반복을 제외 |
| §11~15 / B4·m2·m3 | 같은 Work·IR/MSC·readback·이중 실패·시험 의도 유지. 정적/사용자 시험을 분리 배치 |
| r0012 §1~10 | 세 실행 모드와 RP1~5, 제품 시험 사용자 소유 유지. FULL의 Seed 선실행을 전체 선판정으로 대체. 양쪽 문서의 옛 전이표·쓰기 gate를 이 문서 §6~8로 통일 |

기존 T01~30, N01~11, RP-T01~08의 시험 의도는 §9 차수에서 회수. 제품 실행이 필요한 T12/T15와 T21의 제품 부분은 사용자 I6로 배정. T22 정상 진입점 자율 회수와 T21 정적 부분은 I5/I6에서 별도 집계. G0에서 실제 기능·권한을 확인하기 전에는 리뷰 지적을 구현 완료로 닫지 않음. [r0011 원문](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/dce2fc479fc644731837ee349ceb0ded618fa975/collab/projects/L1-WORKSPACE-RAG-20261111-001/L1_CHANNEL_RECOVERY_AUTONOMOUS_FIX_PIPELINE_MICRO_DESIGN_HANDOFF_r0011_20261201_KST.md)

| 차수 | 기존 의도 재검증 |
|---|---|
| I0 | T23/T29 현행 버전·기준선·고정 원문 |
| I1 | T01~T06, N04/N08, RP-T01~RP-T06/RP-T08 입력·선정·반례·프로필. T04의 전체 전이는 I2/I5까지 반복 |
| I2 | T07/T13/T16/T17/T24~T27, N02/N03/N11 후보·권한 있는 조회·pin·그래프·비교 |
| I3/I4 | T08~T11/T18/T19/T30, N01/N04/N09, RP-T07 정책·락·격리·부작용·실제 승인 양성 diff |
| I5 | T14/T18/T20~T22/T28, N05~N08, RP-T07 정적 회귀·fixture·회수. T14에는 정적 계약 digest 변조와 always-PASS를 사용 |
| I6 | T12/T15/T21의 사용자 제품 증빙, N10 증빙 대조, T22/T23/T29 정상 진입점·호환성·정본 대조 |

## 11. 아키텍처 반영 범위와 G0 전달문

설계 승인 이후의 아키텍처 개정 후보는 00절 수동 전달/로컬 자율/갱신·Job 구분, 01~02절 Fix Workflow와 Recovery/Code Fix의 결속, 03절 기존 Writer의 보고·사용자 제품 시험 역할, 04절 실제 검증 수준과 버전. Viewer/Kernel/Converter/Updater의 소유 원본과 접근 규칙을 재사용. 개정 승인 시 CoWork 정본과 L1Work 인계본을 같은 내용으로 검증. Recovery 도입이 Source Map 구축, 운영 Job 활성화, 새 DB·UI, 다른 스킬 전체 수정의 선행 조건이 되지 않게 유지.

**업무 GPT → 로컬 Agent에 수동 전달할 첫 프롬프트**

```text
기존 Work L1-WORKSPACE-RAG-20261111-001의 Channel Recovery 저사양 파일럿을 준비해 주세요. 이번 요청은 G0 읽기 전용입니다. 기존 비-timeout PR/CL Seed 1건과 기존 보고/영수증을 먼저 찾고, 원문에 접근할 수 있는 범위에서 다음을 확인해 주세요.

1. 활성 Recovery 진입점/버전/해시, 실제 모델과 실효 문맥, 현재 후보 누락 재현 근거 또는 기존 결과를 확인해 주세요.
2. Issue/Code Analyzer의 읽기 전용 action, before/after/current의 repo·revision·target/build, 승인된 읽기 범위를 확인해 주세요. Source Map은 P0·기존 Reader·pin·ACL을 확인해 주세요. 실제 미구축·노후·관계 결손은 Knowledge Updater 회신용으로 같은 Work에 scope와 근거를 정리하고, 전환 대기나 Reader 장애는 원인·담당을 표시해 주세요. 허용된 원문 조회와 판정에 남은 영향을 함께 적어 주세요.
3. Code Fix local-only, no-build/test, 정책/락/격리 및 하위 hook, 동일 Work의 Fix Workflow 충돌 여부, 기존 Writer/Converter/Viewer readback 지원은 원문·기존 기록의 근거로 확인해 주세요. 활성 여부를 알 수 없으면 UNKNOWN으로 표시해 주세요. 커밋과 푸시를 단계별 영수증으로 회수할 수 있는 Git 실행 경로 및 신규 ref 전용 조건의 증거를 기존 정책·기록에서 확인해 주세요.
4. '항목 | EXISTS/PARTIAL/MISSING/UNKNOWN | 버전·실제 action | 근거/영수증 | 영향 | 담당/재개점' 1개 표로 회신해 주세요. Seed 정보와 기존 결과가 일치하면 재사용하고, 불일치 시 다음 좁은 확인 한 건만 제안해 주세요.

파일/코드·branch·운영 설정 변경, 제품 빌드/시험, 설치, Job 실행 없이 회신해 주세요. 결과에는 전달 가능한 상태·근거 식별자만 담아 주세요.
```

첫 비교는 기존 Seed를 `SIMILAR_RECOVERY / ANALYZE`에서 사용하고, 현재 Seed는 보호됐지만 별도 잔존 후보가 있는 양성을 우선 고정. G0 회신 뒤 업무 GPT는 당시 실제 구현과 이 제안을 `REUSE / CHANGE / HOLD`로 매핑하고, I1~I5에 따라 기존 스킬 개발 사본의 영향 파일·재사용 action·검증 증거를 연결. I4의 로컬 검증과 I5의 제한 게시 검증을 구분. I3에서 기존 provider의 권한 계약이 성립하지 않으면 해당 쓰기 경로에 HOLD를 남김.
