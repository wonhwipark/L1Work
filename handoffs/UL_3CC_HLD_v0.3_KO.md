# UL 3CC High-Level Design (상위 설계서)

**버전:** v0.3 — 검토 반영 초안 (한국어판)  
**원본 작성일:** 2026-12-22 KST (v0.2 원본 2026-12-20 KST) / 한국어판: 2026-12-22 KST  
**템플릿:** HLD Template v1.0-final (2026-03-21), v0.1 구조 유지  
**상태:** 설계 제안 / 미승인 / 미구현 / 시험 미실행  
**요구사항 기준:** UL 3CC Working Requirements v0.1 (FR-01–FR-08; SRS 초안)  
**이전 HLD:** CoWork UL 3CC HLD v0.2 (2026-12-20) 및 v0.1 (2026-12-19); 두 원본 모두 수정 없이 보존  
**참조 설계:** Common UL Data Structure for UL 3CC, 4Tx Expansion and Rank-4 Support v5.0 (2026-06-03)  
**영문 정본:** [UL_3CC_HLD_v0.3.md](./UL_3CC_HLD_v0.3.md) (원본 blob: 2c90df2d53252385b0fd13f850bb25dfe29e139a). 본 문서는 동일 버전의 한국어 검토용 번역이며 설계 승인이나 변경을 의미하지 않는다. MSC와 의사코드는 원문의 기술 표현을 유지한다.

> 근거 표기: **[D]** 논의된 요구사항 또는 사용자 지정 범위, **[H]** 과거 설계 근거(현재 코드에 대한 증거는 아님), **[P]** 검토용 설계 제안, **[TBD]** 가용 근거만으로 확정되지 않은 사항. 과거 명칭은 참조용이며 신규 API 선언이 아니다. 이번 개정에서 상용 소스, RF capability matrix, PHY IPC schema 및 실행 trace는 조사하지 않았다.

## Revision history (개정 이력)

| 버전 | 변경 요약 | 사유 / 영향 |
|---|---|---|
| 0.1 | 6개 시나리오, 8개 작업용 FR, 논리적 책임, 초기 TC01–TC11 | 사용자 논의를 공식 HLD 구조에 반영 |
| 0.2 | 과거 공통 UL 구조 통합, 이벤트/상태 모델, 서로 다른 그룹화 메커니즘, 동작 흐름, 데이터 소유권, 인터페이스, 실패 경로 및 순서별 검증 정의 | FR-01–08 구체화, 2–5장 및 부록 확장; 기존 ID와 v0.1 보존 |
| 0.3 | v0.2에 대한 독립 문서 검토 반영: SLO master 이전을 연속성 기준 T-A/T-B로 분리(OI12), 불변식 I4의 강제 지점 확정 요구(OI11), I9 추가, OI03 부정 종료 시 FR 생존 범위 명시, OI08을 부록 B의 선행 조건으로 지정, 소스 ownership 조사(OI01)가 그에 의존하는 결정보다 앞서도록 권장 검토 순서 수정 | 신규 시나리오·FR·모듈·인터페이스 없음. v0.2의 모든 ID 보존, 추가만 수행. 검토는 문서 한정이며 소스·RF capability·PHY schema·실행 근거를 확보하지 않았다 |

## 1. Background (배경)

### 1.1 Purpose (목적)

기존 UL 2CC 제어 및 자원 관리 Architecture를 확장하여 PCell과 두 SCell을 지원한다. 혼합 UL CA / PUSCH-less SRS CS 구성과 연속 인트라밴드 Single LO 공유를 포함한다. 세 Cell이 구성되더라도 세 개의 PUSCH가 동시에 송신된다고 가정하지 않으며, Cell lifecycle 이벤트에 따라 UL 역할, 공유 RF 소유권 및 Switching 가능 조건이 어떻게 바뀌는지 정의한다. [D]

선행 지식: NR CA, 2T2T를 포함한 UL Tx Switching, SRS Carrier Switching(SRS CS), PCell/SCell configuration 및 activation, RF/BB 자원 할당, PHY path mapping, Single LO(SLO).

6월 공통 UL 설계에서는 Cell별 configuration과 공통 L1C/HAL path mapping 경계를 정의하였다. [H] 이번 개정은 그 기반을 UL 3CC 동작 및 절차에 특화한다. 별도 4Tx/Rank-4 Feature를 재설계하지 않으며 과거 Architecture가 실제 적용되었다고 단정하지 않는다.

### 1.2 Scope (범위)

**포함:** 3개 Cell context, 순차 및 일괄 configuration, activation/deactivation/reconfiguration/release, n66+n41C SLO 그룹 및 2T2T 관계, n66+n41A+n41A 혼합 UL CA/SRS CS 및 이중 SRS CS, SLO master 재선정, SRS target 선택과 Switching/복귀, 자원 및 path 정합성, UL 2CC 회귀 검증.

**제외:** 독립적인 4Tx expansion, Single Carrier Rank-4, PHY scheduling/precoding 상세, RF DRV 내부 알고리즘, MRA 내부 할당 알고리즘, 주기적 antenna/DAC switching 구현 및 사용자 지시에 따른 NFR 상세 논의. 기존 공식 목차와 원본 문서는 변경하지 않는다.

## 2. General Description (일반 설명)

### 2.1 Overview (개요)

#### 2.1.1 Purpose & Role (목적 및 역할)

핵심 설계 변경은 2개 Cell 가정에서 공유 자원 관계를 포함한 Cell별 모델로 전환하는 것이다. 각 구성 Cell은 독립적인 lifecycle, UL 역할, eligibility를 갖는다. 공유 그룹은 고정 SCell index가 아닌 명시적인 멤버십과 소유권을 갖는다.

| 구분 | UL 2CC 출발점 | UL 3CC 목표 |
|---|---|---|
| Cell 표현 | 논의된 기준의 PCell + SCell 1개 | PCell + 독립적인 SCell 2개 |
| UL 역할 | 기존 UL CA / Switching 역할 | Cell별 PUSCH-capable 또는 PUSCH-less SRS CS |
| LO | 기존 RF 구성 | 조건을 만족하는 n41 intra-band S1/S2 SLO 및 master 변경 |
| Switching 관계 | 기존 pair 동작 | 구성된 P/S2 2T2T 관계 보존, 1개 또는 2개 SRS CS target 독립 관리 |
| Path 할당 | 기존 RF/BB 할당 | 영향받는 Cell/그룹 전체 mapping 검증, 무관한 사용 주체 유지 |
| Activation 순서 | 기존 2CC 절차 | 고정 도착 index가 아닌 유효한 configuration/activation/deactivation 순서 조합 |

왼쪽 열은 설계 출발점이며 현재 코드 조사 결과가 아니다. 과거 설계에서 이미 Cell별 일반화가 제안되었으므로 코드 변경 전에 적용 여부를 확인한다. [H/TBD]

### 2.2 Assumptions and Constraints (가정 및 제약)

P = PCell n66, S1 = SCell #1 n41, S2 = SCell #2 n41. S1/S2는 시나리오상 식별자이며 물리 index, 주파수 순서, RF path 또는 master를 보장하지 않는다.

| 조합 | P | S1 | S2 | 관계 / 조건 |
|---|---|---|---|---|
| C — n66+n41C | n66, PUSCH-capable | n41 UL Cell | n41 UL Cell | S1/S2 연속 intra-band, 논의된 140 MHz SLO 조건, 기존 P/S2 2T2T 시나리오 |
| A+A — n66+n41A+n41A (혼합) | n66, PUSCH-capable | n41 UL CA Cell | n41 DL SCell, PUSCH-less SRS CS | P/S1 기본 UL CA; S2는 조건 충족 시 SRS-only |
| A+A — n66+n41A+n41A (이중 SRS CS) | n66, PUSCH-capable | n41 PUSCH-less SRS CS | n41 PUSCH-less SRS CS | 두 SRS target, 독립 lifecycle |

[D] C 조합의 SLO는 **S1과 S2 사이**이며 P와 S1 사이가 아니다. 사용자가 이전 PCell 조합을 정정하였다. A+A가 자동으로 연속 주파수 또는 SLO 가능 조건을 의미하지 않는다. 사용자가 140 MHz를 제시했지만 정확한 주파수 span 계산식, BW 조합 및 RF capability 조건은 TBD(OI03)이다. 2T2T는 구성된 UL Tx Switching 관계(SC-01의 P/S2)이며 동시 4Tx, PUSCH 3개 동시 송신 또는 특정 RF/BB path 수를 보장하지 않는다. 이중 SRS CS도 두 target의 동시 SRS 송신을 의미하지 않는다. Donor, timing, RF/BB 제약 및 arbitration은 확인 필요(OI04/OI09).

[P] 네트워크 Cell lifecycle, 역할/관계 configuration, 실제 RF/PHY 적용 상태의 세 층을 독립적으로 취급한다. 논리적인 eligibility가 실제 송신 허용을 보장하지 않는다.

## 3. Architecture (아키텍처)

### 3.1 Refinement of Requirements (요구사항 구체화)

사용자 지시에 따라 NFR 상세 구체화는 보류한다. 작업용 FR은 4.2장에서 구체화한다. 다음 기능적 설계 조건은 모든 시나리오에 적용된다.

- Configuration으로 Cell 역할, activation/deactivation으로 lifecycle eligibility를 판단하며 성공한 RF/PHY 적용으로 실제 사용 가능한 runtime path를 확정한다.
- 관계 멤버십 및 master는 고정 SCell 번호가 아닌 Cell 식별자와 가용 capability로 판단한다. Configuration만으로 path를 활성화하면 안 된다.
- SRS-only Cell은 configuration, activation, runtime 조건이 충족될 때만 유효한 SRS 후보이며 PUSCH target이 아니다.
- 그룹 전환 시 다른 유효 멤버 및 무관한 UL path를 보존한다. 공유 소유권을 안전하게 적용할 수 없다면 성공 처리하지 않는다.
- 지원되는 2개 Cell 동작은 측정 기반 baseline과 비교하여 회귀 검증한다. FR-08은 작업용 제안이며 승인된 SRS가 아니다.

**OI03이 부정으로 닫히는 경우의 범위.** 140 MHz SLO eligibility 조건은 6개 시나리오 중 2개를 좌우하므로 생존 범위를 미리 적는다. Eligibility가 성립하지 않거나 논의보다 현저히 좁은 것으로 확정되면 FR-06·FR-07은 비활성이 되고 SC-05는 해당 없음이 된다. SC-01은 SLO 공유 없이 S1을 추가하는 범위로 축소되며 구성된 P/S2 2T2T 관계는 그대로 유지된다. FR-01은 그 축소된 형태로 생존한다. FR-02~FR-05(A+A, SRS CS)와 FR-08은 영향받지 않는다. 이때 그룹 메커니즘을 비활성 경로로 유지할지 제거할지는 OI03 종료 시 결정하며 여기서 가정하지 않는다. [P]

### 3.2 Design Rationale (설계 근거)

| 결정 | 설계 근거 | 근거 / 상태 |
|---|---|---|
| DD01/DD02 | UL 3CC 범위, C와 A+A 구분 | [D] |
| DD03/DD04 | SLO 멤버는 S1/S2, active master deactivation 시 유효한 잔존 Cell이 인계 | [D] |
| DD05 | SRS CS target 하나를 deactivation 해도 잔존 active target 유지 | [D] |
| DD06 | Cell lifecycle과 그룹/Switching 판단 분리 | [P], v0.1 확장 |
| DD07 | 템플릿 유지, NFR 상세 보류 | [D] |
| DD08 | 유효한 active 멤버가 없으면 active master 제거 | [P] |
| DD09 | 공통 Cell별 L1C/HAL Architecture 및 기존 path mapping 경계 재사용; 신규 독립 manager 필수 아님 | [H/P], 현재 코드 확인 |
| DD10 | 평가 → 검증/해결 → 적용 → 실제 상태 정합화 분리; 영구적인 allocation/configuration 중복 snapshot 대신 단일 논리적 관리 주체 유지 | [H/P] |
| DD11 | SLO 그룹 멤버십, 2T2T pair, SRS CS target 관계 구분 | [P] |
| DD12 | 초기 SLO master: 기존 유효 owner 유지 우선, 없으면 유효한 잔존 Cell 선택, 동률 기준은 고정 index 대신 기존 정책 | [P/TBD] |
| DD13 | SRS switch context에 target 및 복귀 의미 유지; 유효하지 않은 pending target 제거 시 active/return 상태 보존 | [P] |
| DD14 | 관련 업데이트를 검증된 단일 영향 자원 변경으로 처리; 소스 확인 후 기존 직렬화 및 completion 메커니즘 활용 | [P/TBD] |

참조 v5.0 설계는 L1C/HAL 경계, Cell별 configuration store, allocation/configuration 구분 및 layer별 path mapping을 유지한다. 이전 주기적 Tx Switching 설계는 평가, 충돌 해결 및 적용의 분리를 제안한다. 다만 antenna/DAC switching 설계이므로 구성형 2T2T 또는 SRS CS와 동일 Feature가 아니다. 원칙만 재사용한다. [H]

### 3.3 Architecture Description (아키텍처 설명)

#### 3.3.1 Structural / Module View (구조 및 모듈)

```mermaid
flowchart TD
    N[RRM / L2 / DRX events] --> C[BCH / DRX / Front Controller]
    C --> M[MRA allocation]
    M --> C
    C --> T[TxCfgMngr: per-cell configuration]
    T --> E[Proposed logical evaluation: roles / SLO / 2T2T / SRS CS]
    E --> V[Validate affected RF and BB mapping]
    V --> Q[TxCmdMngr: command generation]
    Q --> H[HAL: RfProc and PHY Interface]
    H --> R[RF DRV]
    H <--> P[PHY]
    H -. completion / reconciliation: TBD .-> C
```

위 명칭과 경로는 과거 v5.0 참조이며, 평가 및 검증 영역은 논리적 추가 사항이다. 구체 class/function 배치는 현재 소스 확인이 필요하다.

| 과거 구성요소 | 과거 책임 | UL 3CC 변경 제안 | 소유권 경계 |
|---|---|---|---|
| BCH / DRX | Configuration 및 activation 이벤트 수신, Front configuration 요청 | 두 SCell 식별, Cell별 이벤트 및 역할 정규화, 유효 이벤트 순서 유지 | RF path 선택하지 않음 |
| Front Controller | MRA allocation 요청, 결과 반영, configuration trigger | 영향 Cell/그룹 결정, lifecycle/resource 전환 조정 | Vendor RF 알고리즘 없음 |
| MRA | RF/BB allocation | 영향 자원을 포함한 유효 요청 처리, 허용되는 기존 유효 할당 유지 | 할당 내부 TBD/HLD 외 |
| TxCfgMngr | TxCfgInfoDb / TxPathMap 관리 | Cell 역할 및 관계 도출 확장, SLO master 및 SRS target 논리 상태(배치 TBD) | Cell configuration 단일 논리적 관리 주체 |
| TxCmdMngr | TX_ONOFF_CMD 생성 | 검증 결과에서 일관된 mapping 및 필요한 기존 command 생성 | 독립적인 충돌 정책을 만들지 않음 |
| HAL RfProc | Command 해석 및 RF 설정 | 기존 지원 메커니즘으로 검증된 path/LO 변경 적용 | 실제 공유 LO 시퀀스와 확인 TBD |
| HAL PHY Interface | Activation/path mapping을 PHY로 전달 | 정확한 SCell context 전달 및 lifecycle 결과와 path apply 동기화 | 기존 IPC 호환 확인 필요 |
| PHY/RF DRV | Path mapping 사용 / RF 적용 | Timing 및 허용 switching behavior 확인; 알고리즘 제안 없음 | 실제 계약 TBD |

#### 3.3.2 Behavior View (Optional) (동작 관점)

[P] 일반화 절차 — 실제 함수명 아님:

```mermaid
flowchart TD
    A[Configuration / activation / deactivation / resource / SRS event] --> B[Validate identity and legal transition]
    B --> C[Derive per-cell candidate role and lifecycle]
    C --> D[Evaluate SLO and master / pair / SRS targets]
    D --> E[Resolve affected RF/BB paths and peer constraints]
    E --> F{Valid and apply required?}
    F -->|No path change| G[Accept configuration only]
    F -->|Apply required| H[Issue existing RF/PHY procedures]
    H --> I{Required completion received?}
    I -->|Success| J[Reconcile actual applied state]
    I -->|Failure or uncertain| K[Preserve or reconcile according to actual partial result]
    F -->|Invalid| K
```

Configuration의 수락과 실제 적용된 path 상태를 구별한다. 필요할 경우 임시 후보/in-flight correlation을 사용하며 영구적인 독립 Cell configuration snapshot을 도입하지 않는다. 이벤트 소유권 및 completion correlation은 TBD이며 신규 IPC를 의미하지 않는다. 이전 completion으로 더 최근 수락 상태의 효과를 덮어쓰지 않아야 한다.

### 3.4 Architecture Candidate (Optional) (아키텍처 후보)

| 후보 | 설명 | 장점 | 위험 |
|---|---|---|---|
| A (검토 권장) | 기존 Cell별 Tx configuration 경로 확장 및 관계 평가의 논리적 책임 집중 | 기존 절차 재사용, 단일 상태 관리 주체, 중복 최소화 | 기존 2CC 가정 및 그룹 변경 경계가 여러 곳에 분산되었을 수 있음 |
| B | 별도 그룹/Switching manager 추가 | Cell 간 조정 명시화 | 추가 소유권 및 상태 동기화, 중복 가능 |
| C (비권장) | P/S1/S2 특수 case 개별 수정 | 초기 국소 수정 규모 작음 | 고정 index 의존, 순서 조합, 공유 path 해제 및 회귀 위험 |

### 3.5 Architecture Evaluation (Optional) (아키텍처 평가)

A는 우선 검토 방향이지 **최종 모듈 배치가 아니다.** 기존 소스에서 Cell, 자원, 적용 상태의 현재 소유권을 확인한다. 기존 SLO/SRS CS manager가 있다면 중복 개발하지 않고 재사용한다. A로 공유 상태 소유권을 안전하게 표현할 수 없을 때만 B를 재검토한다. 소스 조사 및 module owner 검토로 OI01/OI08을 해결한다.

## 4. Operation Scenarios (동작 시나리오)

### 4.1 Functional Scenarios Overview (기능 시나리오 개요)

| SC | 조합 | 시작 → 이벤트 → 목표 | 핵심 변경점 |
|---|---|---|---|
| SC-01 | C | P+S2 2T2T active → S1 configure → 조건을 만족하는 S1/S2 SLO | 기존 Switching 관계 유지하면서 Cell 추가 |
| SC-02 | A+A | P+UL S1 active → SRS CS S2 추가 | PUSCH와 SRS eligibility 분리 |
| SC-03 | A+A | P active → activation 전에 UL S1 및 SRS CS S2 configure | 유효한 순서 조합에서 동일 역할 |
| SC-04 | A+A | P+SRS CS S1 active → SRS CS S2 추가 → 임의 Cell deact | 독립적으로 유효한 SRS target 2개 유지 |
| SC-05 | C | SLO 그룹 → config/act/deact 순서 및 master 변경 → 잔존 멤버 | Master 선정/재선정 및 공유 소유권 |
| SC-06 | 지원되는 기존 2CC | 세 번째 Cell 없음 또는 3개 Cell 구성에서 복귀 | 측정 baseline 회귀 검증 |

혼합 UL CA/SRS CS 예시는 v0.1 및 사용자 논의대로 A+A이다. 동일한 SRS CS 구성이 C에서도 유효하다고 가정하지 않는다. 두 SRS Cell 일괄 configuration(TC05)은 후보이다. 모든 확장 시나리오에서 PCell은 동작 중이며, 아래 PCell 수립 시퀀스는 참조를 위해 유지했다.

### 4.2 Refinement of Functional Requirements (기능 요구사항 구체화)

다음 FR ID는 **12월 작업 기준**이다. 과거 6월 v5.0 FR-01–04와 범위 및 번호가 다르므로 출처별 참조만 사용한다(부록 A).

| FR | 기능 구체화 | SC / HLD 상세 | 논리적 담당 | 검증 |
|---|---|---|---|---|
| FR-01 | Active P/S2 2T2T에 S1 추가, 유효 동작 유지 | SC-01 / 4.3, 5.1, 5.2 | Front / TxCfg / HAL | TC01 a–d |
| FR-02 | Active P/S1 UL CA에 PUSCH-less SRS CS S2 추가 | SC-02 / 4.4, 5.1, 5.2 | Front / TxCfg / switching owner TBD | TC02 a–d |
| FR-03 | Activation 전에 고정 순서 없이 UL S1 및 SRS CS S2 configure | SC-03 / 4.5, 5.1 | BCH / DRX / Front / TxCfg | TC03 a–i |
| FR-04 | 두 SRS CS target의 독립 선택 지원 | SC-04 / 4.6, 5.1, 5.2 | Switching owner TBD / HAL | TC04, TC05 후보 |
| FR-05 | 상대 Cell deactivation 시 잔존 active SRS CS Cell 유지 | SC-04 / 4.6, 5.1, 5.2 | Front / TxCfg / switching owner / HAL | TC06–08 |
| FR-06 | 연속 S1/S2 SLO 가능 여부 판단, 140 MHz 조건 | SC-01, SC-05 / 4.3, 4.7, 5.1 | TxCfg/SLO owner TBD, MRA | TC01, TC09 |
| FR-07 | 현재 master deactivation 시 active SLO master 선정/재선정 | SC-05 / 4.7, 5.1, 5.2 | SLO owner TBD / Front / HAL | TC09–10 |
| FR-08 | 지원되는 UL 2CC 동작 유지 | SC-06 / 4.8, 5.1, 5.2 | 영향받는 모든 담당 | TC11 |

8개 FR 모두 설계 제안과 검증 연결을 갖는다. 정식 승인, 현재 소스 일치 여부, 정확한 HW eligibility 및 실행 결과는 미확인이다.

### Common Procedure — 기존 제어 흐름 참조

과거 v5.0 설계는 단계들을 구별한다. 현재 실행 가능한 시퀀스가 아니라 참조로 활용한다.

| 단계 | 과거 시퀀스 [H] | UL 3CC 확장 [P] |
|---|---|---|
| PCell allocation | Initial SIB1 → BCH → PATH_CONFIG_REQ → Front/MRA → DB update → PATH_CONFIG_CNF | Cell별 자원 표현 확장, allocation만으로 RF Path ON 수행하지 않음 |
| Init Rach | L2 TX_REQ → DRX PCELL_TX_CONFIG_REQ → Front/TxCfg → TxCmd → TX_ONOFF_CMD → HAL RF control / PHY TX_SWAP_REQ | 기존 PCell path 유지, 실제 흐름 확인 |
| PCell configuration | rrcSetup/rrcReconfiguration → PATH_CONFIG_REQ/CNF; DB update only | Config 이벤트만으로 TX_ONOFF_CMD 생성하지 않음; 실제 trigger TBD |
| SCell config/act/deact | BCH SCELL_STATUS_IND → DRX SCELL_CONFIG_REQ → Front/TxCfg/TxCmd → TX_ONOFF_CMD → HAL RF; Front SCELL_ACTDEACT_CMD → HAL → PHY SCELL_ACTDEACT_REQ/CNF → TX_SWAP_REQ | 고립된 고정 slot이 아닌 두 SCell의 영향 관계 평가, 검증 후 기존 메시지 timing/confirmation 계약 활용 |

```mermaid
sequenceDiagram
    participant NW as RRM / L2
    participant C as BCH / DRX
    participant F as Front / MRA
    participant T as TxCfg / TxCmd
    participant H as HAL
    participant P as PHY
    Note over NW,P: Historical common UL flow (v5.0)
    NW->>C: Initial SIB1
    C->>F: PATH_CONFIG_REQ
    F->>T: Allocation result / DB update
    F-->>C: PATH_CONFIG_CNF (no RF ON)
    NW->>C: TX_REQ
    C->>F: PCELL_TX_CONFIG_REQ
    F->>T: Prepare command
    T->>H: TX_ONOFF_CMD
    H->>P: TX_SWAP_REQ (after RF control)
    NW->>C: rrcSetup / rrcReconfiguration
    C->>F: PATH_CONFIG_REQ
    F->>T: Update configuration only
    F-->>C: PATH_CONFIG_CNF
    loop Affected SCell lifecycle operation
      C->>F: SCELL_CONFIG_REQ
      F->>T: Evaluate role and relationships (proposed delta)
      T->>H: TX_ONOFF_CMD if needed
      F->>H: SCELL_ACTDEACT_CMD
      H->>P: SCELL_ACTDEACT_REQ
      P-->>H: SCELL_ACTDEACT_CNF
      H->>P: TX_SWAP_REQ
    end
```

설계 변경 제안은 평가 단계이며 신규 wire message가 아니다. 과거 일반 SCell MSC로부터 SLO master 이전, SRS CS switch/return 및 그룹 변경의 RF/PHY 순서를 확정할 수 없다.

### 4.3 Scenario #1 — Incremental 2T2T and SLO sharing (SC-01) (순차 추가)

**선행 조건 [D]:** P=n66 및 S2=n41이 2T2T UL Tx Switching으로 configure 및 active된 상태. S1은 미구성. 신규 구성은 n66+n41C이며 S1/S2는 제시된 140 MHz 조건 내 연속일 수 있다.

**핵심 동작 [P]:**

1. S1 configuration을 수락하고 Cell 식별자, 주파수/UL 역할 및 S2와의 SLO 관계 가능성을 확인한다. S1이 추가되었다는 이유만으로 P/S2 pair를 변경하지 않는다.
2. S1/S2 연속 배치 및 실제 RF capability를 평가한다. 구성된 그룹 후보와 active/applied 그룹 구분. Eligibility 미확인 시 SLO로 단정하지 않으며 기존 비공유/미지원 처리 적용(TBD).
3. 영향 집합(S1, S2, 공유 LO, 필요한 경우 관련 P/S2 관계 및 mapping)을 결정하고 기존 담당을 통해 RF/BB allocation 요청 및 검증.
4. 유효 trigger로 S1이 activation되면 active master 선택. 기존 유효/applied S2 owner 유지 우선을 **제안**한다. 실제 초기 master 규칙 및 HW 선행 조건은 TBD.
5. 허용된 그룹/mapping 변경 적용 후 RF/PHY 실제 상태 정합화. 네트워크 구성 및 capability가 허용하는 경우 P/S2 2T2T 의미 유지.
6. S1 deactivation 시 active eligibility만 제거하며 유효한 S2/P는 유지한다. S1 재activation 시 이전 owner/path 정보를 그대로 쓰지 않고 재평가한다.

```mermaid
sequenceDiagram
    participant N as NW / lifecycle
    participant L as L1C decision
    participant A as Resource owner
    participant H as HAL/RF/PHY
    Note over L,H: P and S2 active: 2T2T
    N->>L: Configure S1
    L->>L: Identify S1/S2 SLO candidate
    L->>A: Validate affected resource set
    Note over L,H: Configuration is not path activation
    N->>L: Activate S1 (legal trigger)
    L->>L: Select valid master and relation
    L->>A: Validate final mapping
    L->>H: Apply existing procedure, contract TBD
    H-->>L: Required completion (TBD)
    L->>L: Reconcile SLO membership/master; preserve pair
```

**기대 결과:** 조건 충족 시 정확한 S1/S2 그룹화, 의도치 않은 P/S2 disable 없음, active 멤버에 대한 유효 mapping, 공유 ownership 중복/해제 오류 없음. 비연속/비유효/span 조건의 negative 검증 포함. 정확한 HW path 수 및 2T2T 공존 capability TBD.

### 4.4 Scenario #2 — Sequential UL CA to SRS CS (SC-02) (순차 구성)

**선행 조건 [D]:** A+A. P와 UL-capable S1이 UL CA로 configure 및 active. S2는 SRS CS 구성을 가진 DL SCell, 즉 PUSCH-less SCell로 도착.

**핵심 동작 [P]:**

1. S2를 PUSCH-less, SRS CS 역할로 저장. PUSCH 부재가 모든 UL 송신 능력 부재를 의미하지 않는다.
2. S2 activation 시 UL CA와 별도로 SRS CS eligibility 평가. P/S1 PUSCH configuration 유지.
3. 유효 SRS 요청에서 기존 SRS CS 정책에 따라 요청 target S2와 허용 source/donor context 식별. 현재 peer/resource 제약 및 허용 송신 window 확인.
4. RF/BB switch mapping 준비. 확인된 경계에서만 적용하고 기존 PHY 메커니즘으로 S2에서 SRS 송신. 필요한 복귀 시점에 유효한 baseline path/ownership 복원.
5. S2 deactivation/release 시 이후 SRS eligibility 제거. 진행 중 switch는 기존 계약대로 안전하게 완료/취소/복원하며 P/S1 active 유지.

```mermaid
sequenceDiagram
    participant N as NW / lifecycle
    participant L as L1C
    participant S as SRS CS logic (owner TBD)
    participant H as HAL/RF/PHY
    Note over L,H: P+S1 UL CA active
    N->>L: Configure S2: PUSCH-less SRS CS
    N->>L: Activate S2
    L->>S: Register eligible target (logical)
    S->>S: SRS request / validate source and target
    S->>H: Switch to S2 via existing procedure (TBD)
    H->>H: SRS occasion on S2
    H-->>S: Switch/return completion (TBD)
    S->>H: Restore authorized baseline mapping if required
    Note over L,H: P/S1 UL configuration retained
```

MSC label은 의미적 단계이며 신규 API/IPC 이름이 아니다. Switch와 return 순서는 실제 scheduler/HW 계약에 따른다. P 또는 S1이 항상 donor라 가정하지 않는다. 사용자 논의의 핵심은 S2에서 PUSCH 없이 SRS를 송신하는 동작이다.

### 4.5 Scenario #3 — Combined configuration (SC-03) (일괄 구성)

**선행 조건 [D]:** P active, A+A. UL S1과 PUSCH-less SRS CS S2를 activation 전에 함께 또는 별도로 구성. 네트워크는 유효한 임의 순서를 선택할 수 있다.

**절차 [P]:** 도착 순서에 의존하지 않고 Cell별 역할 해석. 하나의 다중 Cell configuration 업데이트인 경우 전체 업데이트 평가 후 기존 transaction 의미에 따라 관계 판단. 별도 업데이트는 유효한 중간 상태를 수락하고 후속 이벤트에서 재평가하며 configure/eligible된 Cell만 activation. S1 우선, S2 우선 또는 지원되는 일괄 activation에서 S2를 PUSCH 역할로 잘못 전환하지 않는다. 두 번째 activation이 도착하더라도 중간 active 상태를 보존한다. 이후 상태 변경으로 자원 제약이 달라지면 다시 확인한다.

| 단계 | S1 우선 | S2 우선 | 일괄 처리(기존 signaling 지원 시) |
|---|---|---|---|
| Config | UL S1 → SRS S2 구성 | SRS S2 → UL S1 구성 | 두 역할 동시 구성 |
| Activation | S1 active → S2 active | S2 active → S1 active | 지원되는 한 번의 동작으로 둘 다 active |
| 수렴 | P/S1 UL CA, capability 충족 시 S2 SRS CS eligible | 동일 논리 역할 및 유효 관계 | 동일 논리 역할 및 유효 관계 |

유효한 최종 조건이 동일하면 최종 논리 역할/eligibility도 수렴해야 한다. 중간 RF path와 SLO master는 이력 및 allocation에 따라 정당하게 다를 수 있다. Config와 activation 순서는 독립 축(TC03)이다. 지원하지 않는 동시 activation signaling을 가정하지 않는다.

### 4.6 Scenario #4 — Dual PUSCH-less SRS CS (SC-04) (이중 SRS CS)

**선행 조건 [D]:** A+A. P active. S1이 SRS CS로 구성 및 activation된 뒤 S2도 SRS CS로 구성. 두 SCell 모두 PUSCH 역할 없음. 일괄 또는 역순 추가는 검증 범위 확장 후보이며 TC05 확인 필요.

**주요 절차 [P]:**

1. 덮어쓰는 단일 SRS CS SCell 변수가 아닌 Cell 식별자 기반 후보 집합 유지. Lifecycle, SRS CS config 및 capability 제약으로 eligibility 도출.
2. S2 activation 이후 각 유효 SRS 요청의 target 선택. S1/S2 요청이 겹치면 동시 송신 또는 고정 index를 가정하지 말고 기존 scheduler/conflict 정책(TBD)으로 해결.
3. 적용 중/전환 중 target과 구성 target 집합을 구분하고 여전히 유효한 source/mapping으로 복귀할 context 유지.
4. Deactivated Cell만 이후 eligibility에서 제거. Pending/current target이면 허용된 경계에서 안전한 cancel/finish/return 정책 적용. 잔존 유효 Cell은 무효화하지 않음.
5. 둘 다 deactivation되면 SCell 후보 없음. 재activation 시 eligibility 및 path mapping 재도출. Return source가 무효화되면 오래된 mapping 복원이 아니라 적법한 복귀 경로를 정합화/재계산.

| 이벤트 | S1 active | S2 active | 이후 eligible target 집합(다른 조건 충족 시) |
|---|---|---|---|
| P만 동작 | 아니오 | 아니오 | 없음 |
| S1 configure 및 activate | 예 | 아니오 | S1 |
| S2 configure만 수행 | 예 | 아니오 | S1 |
| S2 activate | 예 | 예 | S1, S2 |
| S1 deactivate | 아니오 | 예 | S2 |
| 대안: S2 먼저 deactivate | 예 | 아니오 | S1 |
| 마지막 Cell deactivate | 아니오 | 아니오 | 없음 |

```mermaid
sequenceDiagram
    participant N as NW / lifecycle
    participant L as L1C state
    participant S as SRS CS evaluation
    participant H as HAL/RF/PHY
    N->>L: Configure + activate S1
    L->>S: Eligible set = S1
    N->>L: Configure + activate S2
    L->>S: Eligible set = S1 and S2
    S->>H: Eligible SRS request for S1; switch/return (TBD)
    S->>H: Eligible SRS request for S2; switch/return (TBD)
    alt S1 deactivates first
        N->>L: Deactivate S1
        L->>S: Remove S1; preserve S2
    else S2 deactivates first
        N->>L: Deactivate S2
        L->>S: Remove S2; preserve S1
    end
    Note over S,H: Reconcile pending/current target before next switch
```

**핵심 시험:** SRS 진행 중이 아닐 때, 준비 중, target 적용 중, 복귀 중 각각 S1 우선 및 S2 우선 deactivation. Deactivated peer로 인해 잔존 configuration이 삭제되면 안 된다. 정확한 취소/복귀 timing은 TBD.

### 4.7 Scenario #5 — SLO Master lifecycle (SC-05) (Master 선정 및 이전)

**선행 조건 [D]:** C; n41 S1/S2가 확인된 SLO eligibility를 충족. 구성 멤버, active eligible 멤버, 실제 RF 적용 owner를 구별한다. Active master는 논리적 역할이다. 필요할 경우 activation 전 HW 준비 owner는 별개 개념이며 확인이 필요하다.

**선정 정책 제안:** 현재 active master가 여전히 유효하며 configuration/resource 정책상 유지 가능하면 유지. 그렇지 않으면 유효한 잔존 active 멤버 선택. 현재 유효 master 없이 후보가 둘이면 검증된 초기 선정/tie-break 정책(TBD) 사용. 유효 active 멤버가 없으면 active master 제거. 실제 LO hold/release timing은 RF 계약을 따른다. Master를 PCell 또는 SCell index와 동일시하지 않는다.

| 전환(별도 명시 없으면 둘 다 구성 및 SLO eligible) | 이전 상태 | Trigger | 제안 결과 |
|---|---|---|---|
| M1 | Active master 없음 | S1 먼저 activation | Master S1 (후보 정책) |
| M2 | Active master 없음 | S2 먼저 activation | Master S2 (후보 정책) |
| M3 | Master S1 | S2 activation | 유효하면 S1 유지 (후보 정책) |
| M4 | Master S2 | S1 activation | 유효하면 S2 유지 (후보 정책) |
| M5 | Master S1, S2 eligible/active | S1 deactivate 또는 eligibility 상실 | S2로 이전 [D] |
| M6 | Master S2, S1 eligible/active | S2 deactivate 또는 eligibility 상실 | S1로 이전 [D/P, deact 외 조건은 제안] |
| M7 | Master S1 또는 S2, peer inactive | 마지막 eligible 멤버 deactivate | Active master 없음 [P] |
| M8 | Master 계속 유효 | Non-master deactivate | Master 유지, peer active membership 제거 [P] |
| M9 | Master 없음, 한 동작으로 둘 다 eligible | 그룹 activation | Tie-break TBD |
| M10 | 기존 그룹 | Frequency/BW/role 변경으로 그룹 무효화 | 재계산/해체, apply 전 독립 자원 처리 검증 [P/TBD] |

**이전 절차 [P]:**

1. 현재 master 제거 또는 eligibility 상실 감지. 최신 유효 Cell 상태에서 잔존 멤버 계산.
2. 신규 유효 owner, 영향 mapping, 자원 사용 주체 및 현재 RF/PHY 상태 식별. Resource/HAL owner와 allocation 및 안전한 적용 경계 확인.
3. Switching/공유 LO 재configuration과 이전 owner의 active 참조 제거를 조율한다. **괄호 안의 대안들은 수락 기준이 서로 다른 물리적으로 별개인 두 동작이므로 구분해야 한다.** [P/TBD]
   - **T-A — 장부 이전.** 공유 LO의 주파수와 설정은 그대로이고 소유권 기록과 참조만 이동한다. 잔존 Cell의 UL 송신은 중단되지 않는다. 남는 위험은 오래된 참조와 중복 소유이며 I2·I6이 덮는다.
   - **T-B — 재설정 이전.** retune, release/reallocate 또는 기타 RF 재구성이 수반되어 잔존 Cell의 UL 송신이 실제로 중단된다. 이 경우 허용 중단 구간, 상위 계층 영향 및 재개 조건이 FR-07의 수락 기준이 된다.
   어느 경우인지는 RF/HW 계약에 종속되며 OI12에서 확정한다. 확정 전에는 T-B를 가정하고 중단 가능성을 보고한다. 두 경우를 구분하지 않은 단일 "이전 성공" 판정을 사용하지 않는다.
4. 필요한 completion을 수신한 후에만 실제 ownership 정합화. 잔존 Cell이 필요한 공유 LO는 해제하지 않는다. RF/PHY 상태가 유효하기 전 신규 master 적용 성공을 보고하지 않는다.
5. 이전 실패 시 정상 연속 동작으로 보고하지 말고 검증된 recovery/defer/reconciliation을 따른다. 소스 확인된 rollback protocol은 가정하지 않는다.

```mermaid
stateDiagram-v2
    [*] --> NoMaster
    NoMaster --> MasterS1: S1 first eligible (proposal)
    NoMaster --> MasterS2: S2 first eligible (proposal)
    MasterS1 --> MasterS1: S2 joins or leaves; S1 valid
    MasterS2 --> MasterS2: S1 joins or leaves; S2 valid
    MasterS1 --> Transfer12: S1 deact; S2 eligible
    Transfer12 --> MasterS2: Confirm valid applied owner
    MasterS2 --> Transfer21: S2 deact; S1 eligible
    Transfer21 --> MasterS1: Confirm valid applied owner
    MasterS1 --> NoMaster: Last member deact
    MasterS2 --> NoMaster: Last member deact
    Transfer12 --> Reconcile: Failure/uncertain
    Transfer21 --> Reconcile: Failure/uncertain
    Reconcile --> NoMaster: No valid owner after recovery
    Reconcile --> MasterS1: Valid S1 after recovery
    Reconcile --> MasterS2: Valid S2 after recovery
```

Tie-break, 두 멤버가 모두 active되기 전 SLO 그룹 처리, retention/calibration 조건, RF 자원 release 및 정확한 오류 전환은 미결 사항이다. 이전 중 잔존 Cell의 UL 연속성(T-A 대 T-B)도 미결이며 OI12로 추적한다. 임의 RF path 사이에서 LO를 물리적으로 전환하라는 지시가 아니다.

### 4.8 Scenario #6 — UL 2CC regression (SC-06) (회귀 검증)

세 번째 Cell을 구성하지 않고 현재 지원되는 두 Cell UL CA, UL Tx Switching 및 SRS CS 절차를 해당되는 경우 반복한다. Cell lifecycle, RF/BB path mapping, command/confirmation 시퀀스 및 실제 UL 동작을 확보한 baseline과 비교한다. 유효한 3개 Cell 상태에서 SCell deactivation/release 후 유효한 2개 Cell 상태로 전환하고 세 번째 Cell을 재추가하는 경우도 시험한다. 기능 검증 제안이며 측정 또는 실행 결과는 확보하지 않았다.


## 5. Design Descriptions (Optional) (모듈 설계 상세)

### Module #1 — L1C (Controller / Tx Manager)

#### 5.1.1 Overview / Changes (개요 및 변경)

새 독립 모듈을 필수로 도입하지 않고 기존 Cell별 관리를 확장해 관계 단위 판단을 도출한다. Front는 allocation/configuration을 조정하며 TxCfgMngr는 과거 Cell별 configuration 참조, TxCmdMngr는 기존 command 생성 담당이다. SLO 및 SRS CS 동작의 실제 소유권 확인 필요(OI01). [H/P]

#### 5.1.2 Structure (구조)

과거 v5.0: L1C Controller(BCH, Front, DRX) + Tx Manager(TxCfgMngr, TxCmdMngr), MRA allocation. 제안하는 논리적 책임 묶음: lifecycle/role 정규화, 영향 집합 확장, SLO 선정, SRS CS target 평가, RF/BB mapping 검증, apply 조정. 신규 class를 임의 생성하지 말고 소스 조사 후 검증된 기존 모듈에 배치한다.

#### 5.1.3 Procedure / Behavior (절차 및 동작)

| 이벤트 | 논리적 업데이트 | 적용 경계 / 가드 |
|---|---|---|
| Cell config/reconfig | 식별자/역할, 주파수, 관계 업데이트; 영향 후보 집합 도출 | 암묵적 활성화 금지, config 수락이 path apply를 의미하지 않음 |
| Activation | 요청 전환 표시, 유효 역할/그룹/master 및 RF/BB mapping 검증 | 필요한 절차 성공 시 active path 정합화 |
| Deactivation | 이후 target eligibility 제거, 그룹/master 재계산, 잔존 Cell 유지 | 해제 전에 진행 중 switch 및 공유 자원 처리 |
| Release | Lifecycle/resource cleanup 조건 충족 시 configuration 및 참조 제거 | 오래된 그룹, pending target, 이전 owner 및 재사용 index 참조 방지 |
| SRS request | 유효 target, donor 및 switching window 선택 | 허용 window 및 자원 상태에서만 적용, 복구/정합화 |
| Resource change(예: 기존 peer 상호작용) | 영향받는 유효 관계와 mapping 재평가 | 임의 정책이 아닌 기존 소유권/우선순위 정책 적용 |
| Confirmation / error | 현재 pending operation/영향 식별자와 매칭 후 결과 정합화 | 오래되거나 미확인/부분 결과로 무관한 동작 성공 처리 금지 |

**개념 알고리즘 제안:**

```text
on permitted event:
  validate cell identity, lifecycle, and role change
  derive candidate configuration and impacted relationship closure
  evaluate configured members, active eligible members, and SRS targets
  decide candidate SLO master and preserve applicable UL switching pair
  resolve RF/BB resources through existing owner
  if not valid: follow existing reject/defer/recovery contract (TBD)
  if config-only: record configuration without claiming paths applied
  else: coordinate required apply; reconcile actual result by operation identity
  verify surviving resources, no stale ownership, and valid return mapping
```

영향 관계 집합은 해당 이벤트에 연결된 모든 Cell 및 자원을 포함하며 무조건 3개 Cell 전부를 뜻하지 않는다. 동작이 겹치면 충분할 경우 기존 task/serialization 메커니즘 사용. 임시 pending operation이나 version/correlation token은 제안일 뿐이다. 영구적인 allocation/configuration DB snapshot 분리 금지(과거 최신 상태만 유지하는 방향).

#### 5.1.4 Interface (인터페이스)

| 정보 / 경계 | 과거 참조 | UL 3CC 필요사항 / 상태 |
|---|---|---|
| Configuration 및 lifecycle 요청 | PATH_CONFIG_REQ/CNF, SCELL_STATUS_IND, SCELL_CONFIG_REQ | 실제 Cell 식별자, batch 의미, lifecycle 및 UL 역할 표현 확인 |
| RF/BB allocation | Front → Allocator (MRA), observer update | 영향 자원 범위, 동기/비동기 결과, 실패 계약 확인 |
| Tx update / command 준비 | TxOnOff API, TxCfgMngr → TxCmdMngr | 실제 owner/entry point 확인, 영향 관계에 일관된 mapping 도출 |
| L1C → HAL | TX_ONOFF_CMD with nr_txpath_map_t (과거) | 실제 payload의 Cell/group/path 식별자, 역할 표현 및 수용량 확인 |
| SCell apply | SCELL_ACTDEACT_CMD → HAL/PHY | Cell별/그룹 apply, 순서, completion correlation 확인 |
| SRS CS | 해당 case에 대해 과거 정확한 메시지 미확인 | 기존 trigger, target/donor indication 및 timing/return 계약 식별 |
| SLO master 이전 | 해당 case에 대해 과거 정확한 메시지 미확인 | Owner, 자원 update 및 필요한 RF/PHY 순서 식별 |

위 식별자는 과거 문서의 참조이다. 새로운 API, field, enum, IPC 이름을 강제하지 않는다.

#### 5.1.5 Data Structure (데이터 구조)

과거 v5.0은 scell_idx 기반 TxCfgInfoDb와 Cell별 configuration TxCfgInfoNr_t를 제안했다. TxCellInfo는 frequency/SLO 정보, TxPathMap은 path mapping, IsPcell/IsSlo 및 TxMode는 역할/mode를 요약한다. 해당 문서는 4Tx/Rank-4를 위해 RF path와 layer mapping을 일반화하였다. [H] 본 HLD는 **개념**을 재사용하되 검증되지 않은 binary layout 또는 별도 Rank-4 기능은 재사용하지 않는다. 기존 field 의미, 범위, lifetime 및 indexing 확인. Carrier 수, RF path 수 및 UL rank를 혼동하지 않는다.

| 논리 객체(개념, type 선언 아님) | 필요 정보 | 과거 참조 / 제안 |
|---|---|---|
| Cell별 context (P, S1, S2) | 안정적 Cell 식별자, band/frequency/BW, 구성 lifecycle, 원하는 역할, active eligibility, 유효 allocation/mapping 참조 | TxCfgInfoDb / TxCfgInfoNr_t / TxCellInfo [H]; 역할 field [TBD] |
| SLO 관계 | 구성 후보 멤버, active eligible 멤버, master 식별자(선택적), capability 결과, 공유 자원 참조 | TxSloInfo / IsSlo 참조 [H]; 그룹 ownership [P/TBD] |
| UL Tx Switching 관계 | 구성 pair/combination(SC-01 P/S2), eligibility, applied allocation 참조 | 기존 owner/구조 [TBD] |
| SRS CS 관계 | Cell별 eligibility, 후보 target 집합, selected/pending/applied target, 허용 donor/restore context | 기존 owner/구조 [TBD]; 다중 target 논리 모델 [P] |
| RF/BB/PHY mapping | Cell/layer별 mapping, 물리 path ID, 공유 ownership, applied resource 참조 | TxPathMap / nr_txpath_map_t [H]; 실제 capacity [TBD] |
| 임시 apply context | 영향 식별자, pending action과 예상 completion, 부분 적용 정합화에 필요한 상태 | [P/TBD]; 영구 중복 DB 없음 |

```text
Cell configuration authority (keyed by cell identity)
  P   — role / lifecycle / mapping
  S1  — role / lifecycle / mapping
  S2  — role / lifecycle / mapping

Derived relationships (one logical owner each)
  SLO group             -> S1, S2; optional active master
  2T2T configured pair  -> P, S2 (SC-01)
  SRS CS eligible set   -> S1 and/or S2 (A+A cases)
  RF/BB mapping          -> allocation and shared consumer relationships

Applied/transitioning context
  Actual path state + in-flight correlation + restore context (as needed)
```

Configured/derived/applied 상태는 서로 다른 의미이며 동일 allocation을 독립적으로 유지하는 세 버전이 아니다. 모듈 간 master/target 관리 주체 중복 방지. 과거 예시의 scell_idx 값을 프로토콜 보장으로 취급하지 않는다.

**공유 자원 사용자 추적의 소재를 확정해야 한다.** 불변식 I4(유효한 잔존 사용 주체가 필요한 자원 해제 금지)는 LO 같은 공유 자원의 유효 사용자를 누가 세는지가 정해져야 강제하고 검증할 수 있다. 후보는 (a) allocator(MRA) 내부의 참조 관리, (b) L1C의 SLO 관계 객체가 보유하는 사용자 목록, (c) HAL 적용 상태에서의 도출이다. MRA 내부는 본 HLD 범위 밖이므로 (a)를 선택하면 I4는 여기서 설계할 사항이 아니라 해당 owner와 확인해야 하는 MRA 계약이 된다. 확정 전까지 I4는 강제 지점 없는 선언이며, TC06/TC07의 "잔존 Cell 유지" 판정 기준도 관측 방법이 정의되지 않는다. OI11. [P/TBD]

#### 5.1.6 Rule / Policy / State (규칙 / 정책 / 상태)

| Lifecycle(논리적) | Configured? | Active 확정? | Eligibility 의미 |
|---|---|---|---|
| Absent / Released | 아니오 | 아니오 | SRS/PUSCH/master 후보 아님 |
| Configured inactive | 예 | 아니오 | 구성 관계 후보만 가능 |
| Activating (pending) | 예 | 아직 미확정 | 후보 평가, 실제 apply eligibility는 기존 규칙 적용 |
| Active | 예 | 예 | 역할/capability/resource 허용 시 eligible |
| Deactivating (pending) | 예 | 전환 중 | 신규 요청 제거, in-flight 자원 안전 정합화 |
| Configured inactive after deact | 예 | 아니오 | Config 유지, active eligibility 없음 |

상태명은 개념적 표현이며 실제 상태 머신 및 timing 정의는 TBD. 구성 이전 activation 등 유효하지 않은 순서는 기존 프로토콜에 따라 처리하고 암묵적으로 eligibility를 생성하지 않는다. 유효한 순서 조합에서 독립 Cell 식별자 유지. 필요한 기능 invariant:

- I1 — 새로운 SRS/PUSCH 동작은 유효 Cell만 target으로 지정. PUSCH-less SCell에 대한 PUSCH 허용을 도출하지 않음.
- I2 — 전환 정합화 후 SLO active master는 유효 active 멤버를 참조. 유효 멤버 없으면 active master 없음.
- I3 — 그룹 멤버십과 2T2T/SRS CS 관계는 서로 대체 불가.
- I4 — 유효한 잔존 사용 주체가 필요한 RF 자원 해제 금지.
- I5 — 적용된 RF/BB/PHY mapping은 정합화된 동작과 일치. Configuration만으로 성공 보고 금지.
- I6 — Deactivation/release 시 오래된 Cell/target/master 참조 제거, 무관한 유효 상태 유지.
- I7 — 여전히 유효한 restore context로만 SRS switch path 복구.
- I8 — 기존의 유효한 2개 Cell path 동작 유지(측정 baseline 비교).
- I9 — 현재 지원 조합에서 SLO 그룹(C)과 SRS CS target 집합(A+A)은 동시에 성립하지 않으며 두 관계는 구조적으로 상호작용하지 않는다. 둘 다 필요한 조합이 추가되면 설계를 확장하기 전에 교차 시나리오와 시험을 먼저 정의한다. [P]

#### 5.1.7 Constraints / Notes (제약 및 참고)

140 MHz eligibility 계산식, RF path allocation/공존, 소스 owner 배치, 초기 master 우선순위, 허용 event batching 및 SRS timing은 미확정. 기존 multi-RAT/Dual SIM 자원 메커니즘과의 상호작용 확인; 신규 arbitration 우선순위를 가정하지 않음.

#### 5.1.8 Verification Point (검증 지점)

수락된 Cell role/lifecycle, 후보 및 applied 관계 집합, master 변경 사유, 영향 allocation/mapping, command 생성 사유 및 실제 completion 관찰. 기존 logging/trace hook 활용 우선, 명칭 TBD. TC01–11 및 부록 B 추가 후보 시험을 포함.

### Module #2 — HAL (RfProc / PHY Interface)

#### 5.2.1 Overview / Changes (개요 및 변경)

과거 RF와 PHY 경계 재사용. HAL은 검증된 논리적 mapping을 RF/PHY에 적용하며 기존 지원 HW/interface 계약이 허용하는 경우에만 공유 자원 인계 및 SRS Switching을 실행한다. 기존 ownership이 요구하지 않는 한 L1C 관계 정책을 HAL에 중복 구현하지 않는다.

#### 5.2.2 Structure (구조)

과거 참조: HAL RfProc, RF DRV, PHY Interface. 실제 SLO 제어 또는 SRS CS 전용 구성요소 TBD. Group/owner 식별자가 직접 전달되는지 또는 기존 mapping에서 도출되는지 확인. 검증된 소유 계층에 실제 path 상태 및 필요한 completion 정보 유지.

#### 5.2.3 Procedure / Behavior (절차 및 동작)

| 동작 | 제안 HAL behavior / 검증 |
|---|---|
| 일반 act/deact | 허용 mapping 해석 및 기존 RF/PHY 절차 적용, 올바른 Cell과 결과 매칭 |
| SLO 추가 | 공유 자원 변경 검증, 기존 유효 사용자 유지, 두 n41 멤버를 독립적인 LO 해제로 처리하지 않음 |
| SLO master 이전 | 지원되는 방식대로 안전하게 ownership 이전/reconfigure, 잔존 Cell 유지, RF/PHY mapping 유효 시에만 의미상 성공 |
| SRS CS switch | 기존 허용 timing 및 RF/BB 제약 내 target mapping 적용, 새로운 HW 동시성 가정 금지 |
| SRS return | 유효하고 허용된 mapping만 복원, lifecycle/resource 변경 시 owner와 정합화 |
| Resource/IPC 실패 | 실제 결과 전달(계약에 따른 성공, 미적용, 부분 또는 불명), command 제출만으로 성공 추정 금지 |

기존 v5.0 일반 SCell 흐름은 SCELL_ACTDEACT_REQ/CNF(activation configuration)와 TX_SWAP_REQ(실제 path apply)를 구분한다. [H] 그룹 update 지원 여부, path apply를 확정하는 confirmation과 SRS CS/master 이전 통합 방식은 TBD이다. 정확한 HAL command 순서, retry, timeout, release/retune 정책은 owner 검토 전까지 정의하지 않는다.

#### 5.2.4 Interface (인터페이스)

과거 참조 식별자: TX_ONOFF_CMD, RF_Set_Tx, TX_SWAP_REQ, SCELL_ACTDEACT_CMD, SCELL_ACTDEACT_REQ, SCELL_ACTDEACT_CNF; TxPathMap_t/nr_txpath_map_t mapping. 실제 구조명 및 schema, cardinality, Cell 식별자, RF path encoding, ownership 표현, 순서, 호환성 및 새 필드 필요 여부 확인. 일반 흐름은 SRS 전용 confirmation 또는 SLO handover IPC의 존재 증거가 아니다.

#### 5.2.5 Data Structure (데이터 구조)

필요 의미: Cell/path mapping, 공유 자원 사용자 관계(소유 위치에서), 현재 실제 RF/PHY 적용 상태, pending completion context, SRS switch 안전 복귀 mapping. 검증된 기존 구조 재사용. 과거 layer별 layout은 더 넓은 4Tx/Rank-4 설계를 지원하나 UL 3CC는 지원 조합에 부합하는 검증된 path capacity/구조만 요구한다. 근거 없이 ABI 변경 제안하지 않음.

#### 5.2.6 Rule / Policy / State (규칙 / 정책 / 상태)

멤버 하나가 deactivation된다는 이유로 공유 자원을 해제하지 않는다. 요청만으로 master 전환을 확정하지 않는다. PUSCH-less SCell의 PUSCH path를 활성화하지 않는다. 오래되거나 늦은 confirmation은 실제 protocol correlation을 통해 정합화; 부분 적용은 rollback하기 전에 실제 RF/PHY 상태 식별. L1C와 HAL/PHY ownership이 충돌하는 상태를 묵인하지 않는다.

#### 5.2.7 Constraints / Notes (제약 및 참고)

정확한 RF_Set_Tx 호출 형식, LO calibration/retune, switching guard time, SRS occasion timing, confirmation 의미 및 RF/PHY fail-safe 동작은 승인된 코드와 HW/interface 명세로 확인해야 한다. 근거 없는 숫자 timing이나 retry 횟수 생성 금지.

#### 5.2.8 Verification Point (검증 지점)

RF mapping과 LO ownership(관찰 가능 시), 기존 command payload field, activation confirmation과 실제 path apply, SRS target/donor/return 결과 및 잔존 path 유효성 확보. Cell/관계 상태와 결과 비교. 시험 실행 및 계측 가능 여부 TBD.

## Appendix A. Historical Design Review and Reuse (과거 설계 검토 및 재사용)

| Ref | 검토 소스 | 결과 | v0.2 반영 / 한계 |
|---|---|---|---|
| H1 | Common_UL_Data_Structure_4Tx_HLD_v0_1.md (2026-05-30) | 고정 P/SCell 및 제한적 path mapping 탈피; 초기 공통 UL 표현 | Cell 중심 설계, 과거 초안이지 동작 코드 아님 |
| H2 | Common_UL_Data_Structure_UL3CC_4Tx_Rank4_HLD_v0_3_FULL.txt (2026-05-30) | Allocation/Configuration, ObserverDB/최신 상태, 일반 SCell 요청/CNF/apply 구분 | Config와 실제 apply 분리; 오래된 배열 layout 대신 후속 v5 mapping 구체화 적용 |
| H3 | 4TX_HLD_v3_0.txt (2026-06-02) | L1C/HAL 공통 UL 구조, Cell별 store 및 layer별 mapping, SLO 관련 field | Architecture/상태 근거, 중복 내용은 v5 우선 |
| H4 | 4TX_HLD_v5_0_EN.txt (2026-06-03) | 통합 PCell/SCell MSC, Front/MRA/ObserverDB, TxCfg/TxCmd/HAL 역할, 최신 상태, layer 기반 표현 | 주요 과거 설계 근거, UL 3CC 동작 한정; 별도 Rank-4 설계 제외 |
| H5 | txswitch_transfer_pack_full.txt (주기적 Tx switching v2.8.0 설계 이력) | 평가/해결/apply 분리 및 peer-resource arbitration checkpoint | 개념적 재사용만; 주기적 antenna/DAC switching은 2T2T 및 SRS CS와 다름 |
| H6 | block_hld_txswitchmngr_20260719_2214_KST.md (생성 baseline) | 과거 분석에 periodic intent, peer 검사 및 decision store 기록; flow artifact 없음, apply/IPC 정책 미확인 | 실제 RF/HAL 적용 또는 현재 완전성을 추정하지 않음; 기존 owner 확인 |
| B1 | CoWork UL_3CC_HLD_v0.1.md 및 작업 FR/TC/결정/미결 사항 (2026-12-19) | 6개 시나리오, 8개 FR, 초기 미결 사항 | ID, 범위 및 원본 보존 |
| D1 | 사용자 설계 논의 (12월) | C/SLO 정정, 2T2T 시작 순서, A+A SRS CS 역할, 임의 deactivation 및 master 이전 | 주요 요구 근거; 정식 SRS 승인 아님 |

### Historical-to-current scope crosswalk (과거-현재 범위 대응표)

| 6월 v5 FR(과거 ID) | 관련 12월 작업 FR | 처리 |
|---|---|---|
| H4 FR-01 4Tx 공통 데이터 구조 | FR-01–07 | Cell/path별 표현 개념 재사용, 4Tx 전용 변경 범위 외 |
| H4 FR-02 UL 3CC configuration/activation | FR-01–05, 07 | 독립 lifecycle/순서 및 관계 의미 확장 |
| H4 FR-03 RF/BB allocation | FR-01–07 | 영향 그룹/pair, 자원 소유권 및 복귀 mapping 평가 |
| H4 FR-04 RF Tx control / PHY path 전달 | FR-01–07 | 기존 계약 유지 및 소스로 추가 동작 결정 |
| 과거 회귀 검증 원칙 | FR-08 | 기능 회귀 제안, NFR 상세 제외 |

핵심 차이: 과거 공통 구조는 일반 multi-SCell configuration과 path mapping을 설명하지만 시나리오별 SLO master 정책, SRS CS 다중 target 선택, in-flight deactivation 및 2T2T/SLO 공존 지원 조건을 완전히 결정하지는 않는다. 이것이 실질적인 신규 검토 영역이다. 과거 소스 문서 및 공식 템플릿은 수정하지 않았다.

## Appendix B. Verification Matrix (검증 매트릭스)

모든 시험 **미실행**. 기존 TC01–TC11 보존 및 case 확장. 문자 sub-case 및 TC12–16은 제안이며 승인된 시험이 아니다. 모든 case에서 역할/lifecycle, configured/eligible/applied membership, RF/BB mapping, 현재 master 또는 SRS target, 해당되는 command/confirmation 의미를 관찰한다. 정확한 trace 명칭 및 timing은 OI01/OI04/OI08/OI09 확인 후 확정. **OI08(계측 및 데이터 구조)은 본 매트릭스 확정의 선행 조건이며 병행 활동이 아니다.** 특히 TC13·TC14는 관측 자체가 시험 내용이므로 관측 수단이 존재하기 전에는 설계할 수 없다. 관측 수단이 미정인 기대 판정 기준은 `관측 수단 TBD`로 표시하고 실행 범위에서 제외한다.

| TC | 조합 / 선행 조건 및 이벤트 | 기대 판정 기준 | FR / 상태 |
|---|---|---|---|
| TC01-a | C: P/S2 2T2T active; S1 config만 수행 | S1 config, capability 충족 시 SLO 후보, 의도치 않은 activation 없음 | 01,06 / 논의 |
| TC01-b | C: Config 후 S1 activation | 유효 S1/S2 그룹 및 active master, 지원 시 P/S2 유효 pair 유지 | 01,06 / master 우선순위 TBD |
| TC01-c | C: S1 deact 후 react | 잔존 P/S2 유효, 현재 상태 기준 그룹 재적용 | 01,06 / 제안 |
| TC01-d | C: 유효하지 않은 frequency/span/capability | 미지원 SLO 적용 없음, 기존 무효/비공유 정책 적용 | 06 / 상세 판정 TBD |
| TC02-a | A+A: P/S1 active UL CA; S2 SRS CS config | S2 PUSCH-less, P/S1 변경 없음 | 02 / 논의 |
| TC02-b | S2 activate | Capability 충족 시 SRS target에만 eligible | 02 / 논의 |
| TC02-c | S2 SRS 요청 및 복귀 | 정확한 target/donor 및 허용 복귀; S2 PUSCH 없음 | 02 / timing TBD |
| TC02-d | S2 deact/release | Eligibility 제거, P/S1 유지, 필요 시 안전 복귀 | 02 / 제안 |
| TC03-a–i | A+A: 3가지 config 순서(S1→S2, S2→S1, 일괄) × 3가지 activation 순서(S1→S2, S2→S1, 일괄) | 동등한 유효 최종 상태에서 동일 논리 역할/eligibility, 정확한 중간 상태, signaling 허용 시에만 일괄 | 03 / 유효 조합 확인 |
| TC04-a | A+A: S1 SRS CS active; S2 config | S1 eligible 유지, config만으로 S2 active 안 됨 | 04 / 논의 |
| TC04-b | S2 activate; 다른 occasion에 S1/S2 SRS 요청, 양방향 순서 | 두 eligible target 선택 가능, 각각 유효 switch/return | 04 / timing TBD |
| TC04-c | A+A: 역순 추가(S2 먼저) | 유효 시 대칭적 논리 eligibility | 04 / 제안 |
| TC05 | A+A: activation 전 두 SRS CS Cell 모두 config; 유효 순서 | 후보: 독립 역할 및 eligible 집합 | 04 / 요구 확인 |
| TC06 | 두 SRS CS active; S1 deact | S1 제거, S2 eligible 및 사용 가능 | 05 / 논의 |
| TC07 | 두 SRS CS active; S2 deact | S2 제거, S1 eligible 및 사용 가능 | 05 / 논의 |
| TC08-a/b | 둘 다 deact: S1→S2, S2→S1 | Deactivated target 없음; 마지막 제거로 eligible 집합 비움 | 05 / 논의 |
| TC08-c | 둘 다 deact 후 임의 Cell react | Eligibility 재도출, 오래된 restore/target 없음 | 05 / 제안 |
| TC09-a–i | C: 유효 config/act 순서 교차 조합(TC03과 동일한 3×3) | SLO eligibility 및 유효 master; 초기 우선순위/tie-break TBD | 06,07 / 논의 |
| TC09-j | C: 140 MHz 조건 — 승인 경계 미만/동일/초과 및 비연속 후보 | 승인 RF 공식에 따른 eligibility, 미지원 공유 없음 | 06 / 공식 및 수치 TBD |
| TC10-a | 현재 master S1, S2 active eligible; S1 deactivate | S2로 이전, 잔존 LO 사용자 유지 | 07 / 논의 |
| TC10-b | 현재 master S2, S1 active eligible; S2 deactivate | S1로 이전, 잔존 사용자 유지 | 07 / 논의 |
| TC10-c | Non-master deactivate 후 마지막 master 제거 | 유효 동안 master 유지; 남는 멤버 없으면 active master 제거 | 07 / 제안 |
| TC10-d | 이전 완료 후 기존 master 재추가 | 승인 정책에 따른 유효 master, 오래된 참조 없음 | 07 / 제안 |
| TC10-e | Reconfig로 SLO 무효화 또는 allocation 변경 | 안전 재계산/해체, 정확한 fallback TBD | 06,07 / 제안 |
| TC10-f | SLO master 이전 중 잔존 Cell의 UL 연속성 측정 | T-A는 중단 0, T-B는 측정된 중단이 승인 구간 이내. 구분 미확정 시 중단 가능으로 보고 | 07 / 제안, OI12 |
| TC11-a | 기존 유효 P+SCell UL CA, 세 번째 Cell 없음 | 측정 baseline 일치 | 08 / 제안 |
| TC11-b | 지원되는 기존 2CC UL Tx Switching 및 SRS CS | 측정 baseline 일치 및 정확한 path mapping | 08 / 제안 |
| TC11-c | 3-cell → 2-cell → 3-cell | 잔존 Cell 유지, 재추가 시 역할/그룹 재도출 | 05,07,08 / 제안 |
| TC12 | Target idle/pending/applied/returning 중 TC06/07; peer 및 target 제거 각각 반복 | Deactivated Cell 신규 SRS 없음, 잔존 유지, 안전한 in-flight 처리 | 04,05 / 제안, 계약 TBD |
| TC13 | SLO 이전 중 deactivation, 중복 또는 늦은 completion | 유효하지 않은 owner 확정 금지, 실제 상태 정합화 | 07 / 제안, 계약 TBD |
| TC14 | Allocation 실패, 부분 RF/PHY apply, completion 누락/무효 | 허위 성공 없음, 유효 recovery/reconcile, 가능한 경우 잔존 유지 | 01–07 / 제안, 계약 TBD |
| TC15 | 기존 partner와 SRS 요청 충돌 또는 resource 경합 | 승인 arbitration 준수, 동시 SRS 가정 금지 | 04,05 / 제안, 정책 TBD |
| TC16 | 동일 Cell index release 및 재추가, 역할 reconfiguration, 무효 lifecycle 이벤트 | 오래된 식별/역할/mapping 없음, 기존 protocol로 무효 전환 처리 | 01–07 / 제안 |

## Appendix C. Open Issues and Review Gates (미해결 사항 및 검토 기준)

| ID | 우선순위 | 필요한 결정 또는 근거 | 권장 담당 / 완료 조건 |
|---|---|---|---|
| OI01 | P0 | 실제 UL 2CC/3CC 코드 Architecture, symbol, ownership 확인; SLO/SRS CS 위치 | L1C/HAL 소스 조사: 모듈, 파일/함수, 현재 call flow |
| OI02 | P0 | 초기 SLO master, tie-break 및 추가/재추가 시 기존 owner 유지 정책 승인 | L1 설계/RF owner: 양방향 승인 전환표 |
| OI03 | P0 | 140 MHz 공식, 지원 연속 주파수, RF capability, 2T2T/SLO 공존 확인 | RF/MRA capability matrix 및 예시 |
| OI04 | P0 | 그룹 변경의 정확한 RF/PHY apply/release 순서, completion, 부분 실패/recovery/serialization | HAL/RF/PHY owner: interface 및 timing MSC |
| OI05 | P1 | 이중 SRS CS 일괄 config 및 역순 추가 요구 확인 | Feature owner: FR-04 범위 / TC05 |
| OI06 | P1 | 유효 config/activation 조합, 일괄 이벤트 의미, 무효 전환 처리 | Lifecycle owner: signaling/구현 계약 |
| OI07 | P1 | 정식 SRS 승인, FR-08 회귀 baseline 제안 | Feature owner: 승인 FR matrix |
| OI08 | P1 | 실제 Cell/group 데이터 구조, mapping field, 수용량, 계측 | L1C/HAL: code/ABI 검토 및 trace point |
| OI09 | P0 | SRS CS donor 선택, 두 target 충돌 우선순위, switch/return timing, switching 중 deact | 기존 SRS CS/PHY/RF owner: 승인 절차/MSC |
| OI10 | P1 | 과거 주기적 TxSwitchMngr 적용 가능성; 정책/ownership 중복 방지 | Source owner: 중복 또는 제외 확인 |
| OI11 | P0 | 공유 RF 자원(예: LO) 사용자를 어디서 추적하며 따라서 I4를 어디서 강제·관측하는가 | Allocator/L1C owner: 추적 주체 및 관측 방법 |
| OI12 | P0 | SLO master 이전의 UL 연속성: T-A(장부, 무중단)인지 T-B(재설정, 중단)인지, T-B면 허용 중단 구간 | RF/HAL owner: 실제 LO 처리 시퀀스 및 중단 측정 |

**권장 검토 순서(v0.3에서 수정):** 1) **승인된 기존 L1C/HAL 소스의 ownership 조사(OI01)** — DD09·DD12 및 3.5가 모듈 배치와 "기존 유효 owner 유지"를 현재 소스가 실제로 무엇을 소유하는지에 의존시키므로 아래 결정들보다 선행해야 한다, 2) case 및 band matrix 승인, 3) 초기 master/retain 규칙 결정(OI02), 4) RF capability 및 2T2T/SLO 관계 검증(OI03), 5) SRS CS switch/return 및 자원 interface 조사(OI04/OI09), master 이전 연속성(OI12)과 공유 자원 추적(OI11) 확정, 6) 계측 확정(OI08) 후 MSC/상태/상세 개정 및 검증 실행. 중복 메커니즘 또는 미지원 조합은 구현 전에 수정한다. v0.2에서는 소스 조사가 5단계로, 그에 의존하는 결정보다 뒤에 있었으며 여기서 바로잡았다.

| 검토 차원 | 상태 | 사유 |
|---|---|---|
| 요구사항 Coverage | PASS (초안 mapping 한정) | FR-01–08 모두 SC 및 시험 연결 |
| 템플릿 구조 | PASS (확인된 v0.1 heading 기준) | 1–5장 유지, 부록 분리 |
| 설계 정합성 | TBD | HW eligibility, 초기 master, SRS timing 미승인 |
| 인터페이스 정합성 / 구현 가능성 | TBD | 현재 소스/ABI/HW 계약 미조사 |
| 하위 호환성 / 검증 | TBD | Baseline 측정 및 시험 실행 없음 |
| 공유 자원 및 연속성 | TBD | I4 강제 지점(OI11)과 master 이전 UL 연속성(OI12) 미확정 |
| NFR 상세 검토 | N/A (이번 개정) | 사용자 지시에 따라 보류, 템플릿 삭제 아님 |

**검토 초안 종료.** v0.3은 v0.2에 대한 독립 문서 검토를 반영한 것이며 구현, 정식 승인, 호스트 동작 또는 별도 외부 게시를 주장하지 않는다. v0.2 원본(영문·한국어)은 수정 없이 보존한다. 이번 변경을 만든 검토는 문서 한정이었고 상용 소스, RF capability matrix, PHY IPC schema 또는 실행 trace를 확보하지 않았다. 따라서 OI11과 OI12는 여기서 해결된 것이 아니라 명시적 미결 결정으로 기록했다.

