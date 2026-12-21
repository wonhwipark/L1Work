# UL 3CC High-Level Design

**Version:** v0.3 — Review-Applied Draft  
**Date:** 2026-12-22 KST (v0.2 authored 2026-12-20 KST)  
**Template:** HLD Template v1.0-final (2026-03-21), retained from v0.1  
**Status:** DESIGN PROPOSAL / NOT APPROVED / NOT IMPLEMENTED / TESTS NOT RUN  
**Requirement baseline:** UL 3CC Working Requirements v0.1 (FR-01–FR-08; draft SRS)  
**Previous HLD:** CoWork UL 3CC HLD v0.2 (2026-12-20) and v0.1 (2026-12-19); both originals retained unmodified  
**Reference design:** Common UL Data Structure for UL 3CC, 4Tx Expansion and Rank-4 Support v5.0 (2026-06-03)  

> Evidence notation: **[D]** discussed requirement or user-directed scope; **[H]** historical design evidence, not proof of current code; **[P]** proposed design for review; **[TBD]** unresolved by available evidence. Historical names are reference anchors, not new API declarations. No production source, RF capability matrix, PHY IPC schema, or execution trace was inspected in this revision.

## Revision history

| Version | Change summary | Reason / impact |
|---|---|---|
| 0.1 | Six scenarios, eight working FRs, logical responsibilities, initial TC01–TC11 | Capture user discussion in the official HLD structure |
| 0.2 | Integrate historical common UL structure; define event/state model, two distinct grouping mechanisms, operation flows, data ownership, interfaces, failure paths, and order-sensitive verification | Refine FR-01–08; expand Chapters 2–5 and appendices; retain existing IDs and v0.1 |
| 0.3 | Apply an independent document review of v0.2: split SLO master transfer into continuity cases T-A/T-B (OI12); fix the enforcement point of invariant I4 (OI11); add invariant I9; state FR survival if OI03 closes negatively; make OI08 a prerequisite of Appendix B; reorder the recommended review so source-ownership inspection (OI01) precedes decisions that depend on it | No new scenario, FR, module or interface. All v0.2 IDs retained; additions only. Review was document-only: no source, RF capability, PHY schema or execution evidence was obtained |

## 1. Background

### 1.1 Purpose

Extend the UL 2CC control and resource-management architecture to support a PCell and two SCells, including a mixed UL CA / PUSCH-less SRS CS configuration and contiguous intra-band Single LO sharing. The design specifies how cell lifecycle events change UL roles, shared RF ownership and switching eligibility without assuming that three configured cells imply three simultaneous PUSCH transmissions. [D]

Prerequisites: NR CA, UL Tx Switching including 2T2T, SRS Carrier Switching (SRS CS), PCell/SCell configuration and activation, RF/BB resource allocation, PHY path mapping, and Single LO (SLO).

The June common UL design established per-cell configuration and a common L1C/HAL path-mapping boundary. [H] This revision specializes that foundation for behavior and procedures required by UL 3CC. It neither reopens the independent 4Tx/Rank-4 feature nor asserts that the historical architecture is already deployed.

### 1.2 Scope

**In scope:** three-cell context; incremental and combined configuration; activation, deactivation, reconfiguration and release; n66+n41C SLO grouping and 2T2T relationship; n66+n41A+n41A mixed UL CA/SRS CS and dual SRS CS; SLO master reselection; SRS target selection, switch and return; resource/path consistency; UL 2CC regression.

**Out of scope:** independent 4Tx expansion, Single Carrier Rank-4, detailed PHY scheduling/precoding, RF DRV internal algorithms, MRA internal allocation algorithm, periodic antenna/DAC switching implementation, and detailed NFR discussion per user direction. Existing official heading structure and source documents are not changed.

## 2. General Description

### 2.1 Overview

#### 2.1.1 Purpose & Role

The main design delta is from a two-cell assumption to a per-cell model with shared-resource relationships. Each configured cell has an independent lifecycle, UL role and eligibility. A shared group has explicit membership and ownership rather than a fixed SCell index.

| Dimension | UL 2CC starting point | UL 3CC target |
|---|---|---|
| Cell representation | PCell + one SCell in the discussed baseline | PCell + two independent SCells |
| UL role | Existing UL CA / switching roles | PUSCH-capable vs PUSCH-less SRS CS per cell |
| LO | Existing RF arrangement | Eligible n41 intra-band S1/S2 SLO with changing master |
| Switching relation | Existing pair operation | Preserve P/S2 2T2T relation where configured; manage one or two SRS CS targets independently |
| Path allocation | Existing RF/BB allocation | Validate complete affected cell/group mapping, preserving unaffected consumers |
| Activation order | Existing 2CC procedure | Legal configuration/activation/deactivation permutations, not fixed arrival index |

The left column is the design starting assumption, not a current-code audit. The historic design already proposed per-cell generalization; inspect whether it is present before changing code. [H/TBD]

### 2.2 Assumptions and Constraints

P = PCell n66; S1 = SCell #1 n41; S2 = SCell #2 n41. S1/S2 denote scenario identities, not guaranteed physical index, frequency ordering, RF path or master identity.

| Combination | P | S1 | S2 | Relationship / condition |
|---|---|---|---|---|
| C — n66+n41C | n66, PUSCH-capable | n41 UL cell | n41 UL cell | S1/S2 contiguous intra-band, discussed 140 MHz SLO condition; existing P/S2 2T2T scenario |
| A+A — n66+n41A+n41A (mixed) | n66, PUSCH-capable | n41 UL CA cell | n41 DL SCell, PUSCH-less SRS CS | P/S1 baseline UL CA; S2 SRS-only when eligible |
| A+A — n66+n41A+n41A (dual SRS CS) | n66, PUSCH-capable | n41 PUSCH-less SRS CS | n41 PUSCH-less SRS CS | Two eligible SRS targets; independent lifecycle |

[D] SLO in C is **between S1 and S2**, never P and S1. The user corrected the earlier PCell pairing. A+A does not automatically imply contiguous frequencies or SLO eligibility. The user stated 140 MHz; exact frequency-span formula, bandwidth combination and RF capability conditions remain TBD (OI03). 2T2T is a configured UL Tx Switching relationship (P/S2 in SC-01); it does not prove simultaneous 4Tx, three simultaneous PUSCH carriers, or a specific RF/BB path count. Dual SRS CS does not imply simultaneous SRS on both targets. The donor, timing, RF/BB constraints and arbitration must be confirmed (OI04/OI09).

[P] Treat three layers of state independently: network cell lifecycle, role/relationship configuration, and actual RF/PHY applied state. Logical eligibility does not establish actual transmission permission.

## 3. Architecture

### 3.1 Refinement of Requirements

Detailed NFR refinement is deferred by user direction. The working FRs are refined in Chapter 4.2. The following functional design conditions apply to all scenarios.

- Configuration defines the cell role; activation/deactivation determines lifecycle eligibility; successful RF/PHY application determines usable runtime paths.
- Relationship membership and master selection shall be evaluated from cell identities and available capability, not fixed SCell numbers. Configuration alone must not activate a path.
- An SRS-only cell remains a valid SRS candidate only when the relevant configuration, activation and runtime conditions are satisfied; it is not a PUSCH target.
- A group transition must preserve the other valid member and unrelated UL paths. If shared ownership cannot be safely applied, the transaction must not report success.
- Regression verification shall compare supported two-cell behavior to the measured baseline. FR-08 is a proposed working requirement, not signed-off SRS.

**Scope if OI03 closes negatively.** The 140 MHz SLO eligibility condition gates two of the six scenarios, so the surviving scope must be stated in advance. If eligibility proves unsatisfiable or materially narrower than discussed: FR-06 and FR-07 become inactive and SC-05 does not apply; SC-01 reduces to adding S1 without SLO sharing, with the configured P/S2 2T2T relationship unchanged; FR-01 survives in that reduced form; FR-02–FR-05 (A+A, SRS CS) and FR-08 are unaffected. Whether the grouping mechanism is then retained as an inactive path or removed is decided when OI03 closes, not assumed here. [P]

### 3.2 Design Rationale

| Decision | Rationale | Basis / status |
|---|---|---|
| DD01/DD02 | Scope UL 3CC; distinguish C and A+A | [D] |
| DD03/DD04 | SLO membership is S1/S2; eligible surviving cell takes over when active master deactivates | [D] |
| DD05 | Deactivate one SRS CS target without removing the surviving active target | [D] |
| DD06 | Separate cell lifecycle from group/switching decisions | [P], extends v0.1 |
| DD07 | Preserve template; defer NFR detail | [D] |
| DD08 | Clear active master when no eligible active member remains | [P] |
| DD09 | Reuse the common per-cell L1C/HAL architecture and existing path-mapping boundary; no mandatory new standalone manager | [H/P], validate current code |
| DD10 | Separate Evaluate → Validate/Resolve → Apply → Reconcile; keep one logical configuration authority rather than permanent duplicate allocation/configuration snapshots | [H/P] |
| DD11 | Keep SLO group membership, 2T2T pair and SRS CS target relationship distinct | [P] |
| DD12 | Initial SLO master: retain existing eligible owner if possible; if absent select eligible remaining cell; tie-break via existing policy, not fixed index | [P/TBD] |
| DD13 | SRS switch context maintains target and return/restore semantics; remove invalid pending targets without corrupting active/return state | [P] |
| DD14 | Process related updates as one validated affected-resource change; use existing serialization and completion mechanism after source review | [P/TBD] |

The reference v5.0 design retains the L1C/HAL boundary, per-cell configuration store, allocation/configuration distinction and per-layer path mapping. The earlier periodic Tx Switching design suggests separating evaluation, conflict resolution and application. It concerns antenna/DAC switching, however, not the same feature as configured 2T2T or SRS CS; reuse the principle only. [H]

### 3.3 Architecture Description

#### 3.3.1 Structural / Module View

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

Named components/paths above are historical v5.0 anchors; evaluation and validation are logical additions whose final class/function placement requires current source inspection.

| Historical component | Historical responsibility | Proposed UL 3CC delta | Ownership boundary |
|---|---|---|---|
| BCH / DRX | Receive configuration and activation-related events; request Front configuration | Identify both SCells; normalize cell-specific event and role; preserve valid event ordering | No RF path selection here |
| Front Controller | Request MRA allocation, reflect results, trigger configuration | Determine affected cells/groups and coordinate lifecycle/resource transition | No vendor RF algorithm |
| MRA | RF/BB allocation | Accept eligible request covering affected resources; preserve existing valid allocations as allowed | Allocation internals TBD/outside HLD |
| TxCfgMngr | Manage TxCfgInfoDb / TxPathMap | Extend cell-role and relationship derivation; SLO master and SRS target logical state, placement TBD | One logical authority for cell configuration |
| TxCmdMngr | Build TX_ONOFF_CMD | Generate coherent mapping and necessary existing command(s) from validated result | Do not derive an independent conflicting policy |
| HAL RfProc | Interpret command and configure RF | Apply validated path/LO changes using existing supported mechanisms | Actual shared-LO sequence and confirmation TBD |
| HAL PHY Interface | Deliver activation/path mapping to PHY | Convey correct SCell context and synchronize path apply with lifecycle outcome | Existing IPC compatibility must be inspected |
| PHY/RF DRV | Consume path mapping / apply RF | Verify timing and allowed switch behavior; no algorithm proposed here | Actual contracts TBD |

#### 3.3.2 Behavior View (Optional)

[P] Generic procedure — conceptual, not function names:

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

Configuration acceptance must be distinguishable from applied path state. Use transient candidates/in-flight correlation if required; do not introduce permanent independent cell configuration snapshots. Event ownership and completion correlation are TBD; no new IPC is implied. A later event must not overwrite the effect of a newer accepted state via stale completion.

### 3.4 Architecture Candidate (Optional)

| Candidate | Description | Benefits | Risks |
|---|---|---|---|
| A (recommended for review) | Extend existing per-cell Tx configuration path and centralize relationship evaluation as a logical responsibility | Reuse baseline procedures, one state authority, limited duplication | Existing 2CC assumptions and group update boundaries may be scattered |
| B | Add a dedicated group/switching manager | Explicit coordination across cells | Additional ownership and state synchronization; potential duplication |
| C (not recommended) | Patch P/S1/S2 special cases separately | Small local initial changes | Fixed-index dependency, order permutations, shared path release and regression exposure |

### 3.5 Architecture Evaluation (Optional)

A is the preferred design direction, **not final module allocation**. Existing sources must show where cell, resource and applied-state authority currently reside. If a distinct existing SLO or SRS CS manager owns the behavior, reuse it rather than duplicate it. Candidate B is reconsidered only if shared-state ownership cannot be represented safely in A. Source inspection and module-owner review close OI01/OI08.

## 4. Operation Scenarios

### 4.1 Functional Scenarios Overview

| SC | Combination | Start → event → target | Key delta |
|---|---|---|---|
| SC-01 | C | P+S2 2T2T active → configure S1 → eligible S1/S2 SLO | Add cell while existing switching relation remains valid |
| SC-02 | A+A | P+UL S1 active → add SRS CS S2 | Separate PUSCH from SRS eligibility |
| SC-03 | A+A | P active → configure UL S1 and SRS CS S2 before activation | Same roles over legal order permutations |
| SC-04 | A+A | P+SRS CS S1 active → add SRS CS S2 → either deactivates | Maintain two independently eligible SRS targets |
| SC-05 | C | SLO group → vary config/act/deact order and master → remaining member | Master selection/reselection and shared ownership |
| SC-06 | Existing supported 2CC | No third cell or return from 3-cell arrangement | Measured baseline regression |

The mixed UL CA/SRS CS examples are A+A as captured in v0.1 and user discussion. Do not infer that the same SRS CS configuration is necessarily valid for C. Combined dual-SRS configuration (TC05) remains a candidate. PCell is already operating for these extension scenarios; the historical PCell establishment sequence is retained below for context.

### 4.2 Refinement of Functional Requirements

The following FR IDs are from the **December working baseline**. Historical June v5.0 FR-01–04 have different scope and numbering; use source-specific references only (Appendix A).

| FR | Functional refinement | SC / HLD details | Logical owners | Verification |
|---|---|---|---|---|
| FR-01 | Add S1 to active P/S2 2T2T, preserving valid operation | SC-01 / 4.3, 5.1, 5.2 | Front / TxCfg / HAL | TC01 a–d |
| FR-02 | Add PUSCH-less SRS CS S2 to active P/S1 UL CA | SC-02 / 4.4, 5.1, 5.2 | Front / TxCfg / switching owner TBD | TC02 a–d |
| FR-03 | Configure UL S1 and SRS CS S2 before activation, no fixed order | SC-03 / 4.5, 5.1 | BCH / DRX / Front / TxCfg | TC03 a–i |
| FR-04 | Support independent selection of two SRS CS targets | SC-04 / 4.6, 5.1, 5.2 | Switching owner TBD / HAL | TC04, TC05 candidate |
| FR-05 | Preserve surviving active SRS CS cell through peer deactivation | SC-04 / 4.6, 5.1, 5.2 | Front / TxCfg / switching owner / HAL | TC06–08 |
| FR-06 | Identify eligible contiguous S1/S2 SLO, 140 MHz condition | SC-01, SC-05 / 4.3, 4.7, 5.1 | TxCfg/SLO owner TBD, MRA | TC01, TC09 |
| FR-07 | Select/reselect active SLO master when current master deactivates | SC-05 / 4.7, 5.1, 5.2 | SLO owner TBD / Front / HAL | TC09–10 |
| FR-08 | Preserve supported UL 2CC behavior | SC-06 / 4.8, 5.1, 5.2 | All affected owners | TC11 |

All eight FRs have a proposed design and verification link. Formal approval, current source match, exact hardware eligibility, and execution results are outstanding.

### Common Procedure — existing control-flow reference

The historical v5.0 design distinguishes stages; use it as a reference, not a current executable sequence:

| Stage | Historical sequence [H] | UL 3CC adaptation [P] |
|---|---|---|
| PCell allocation | Initial SIB1 → BCH → PATH_CONFIG_REQ → Front/MRA → update DB → PATH_CONFIG_CNF | Extend per-cell resource representation; allocation alone does not execute RF Path ON |
| Init Rach | L2 TX_REQ → DRX PCELL_TX_CONFIG_REQ → Front/TxCfg → TxCmd → TX_ONOFF_CMD → HAL RF control / PHY TX_SWAP_REQ | Existing PCell path retained; confirm live flow |
| PCell configuration | rrcSetup/rrcReconfiguration → PATH_CONFIG_REQ/CNF; DB update only | Do not generate TX_ONOFF_CMD solely because a config event arrives; actual trigger TBD |
| SCell configuration/act/deact | BCH SCELL_STATUS_IND → DRX SCELL_CONFIG_REQ → Front/TxCfg/TxCmd → TX_ONOFF_CMD → HAL RF; Front SCELL_ACTDEACT_CMD → HAL → PHY SCELL_ACTDEACT_REQ/CNF → TX_SWAP_REQ | Evaluate affected relationship across two SCells, not an isolated fixed slot; use existing message timing/confirmation contract once verified |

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

The proposed delta is the evaluation stage, not a new wire message. RF/PHY order for SLO master transfer, SRS CS switch/return and group updates is **not** established by the historical normal SCell MSC.

### 4.3 Scenario #1 — Incremental 2T2T and SLO sharing (SC-01)

**Precondition [D]:** P=n66 and S2=n41 are configured and active for 2T2T UL Tx Switching. S1 is not configured. The new configuration is n66+n41C; S1 and S2 can be contiguous within the stated 140 MHz condition.

**Core operation [P]:**

1. Accept S1 configuration; identify its cell identity, frequency/UL role and possible SLO relationship with S2. Do not change the P/S2 pair just because S1 arrived.
2. Evaluate contiguous S1/S2 placement and actual supported RF capability. Distinguish configured group candidate from active/applied group. If eligibility is not established, do not assert SLO; follow existing non-sharing/unsupported handling (TBD).
3. Determine the affected set (S1, S2, shared LO, dependent P/S2 relation and mappings where needed). Request/validate RF/BB allocation via existing owner.
4. When S1 is activated under a legal trigger, select an active master. Prefer retaining the already eligible/applied S2 owner as a **proposal**; actual initial master rule and hardware preconditions remain TBD.
5. Apply the authorized group/mapping change; reconcile RF/PHY state. Preserve P/S2 2T2T semantics where the network configuration and capability still permit it.
6. On S1 deactivation, remove its active eligibility; S2 and P remain valid if still configured/eligible. On S1 reactivation, reevaluate instead of reusing stale owner/path state.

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

**Expected:** correct S1/S2 grouping when eligible; no unintended P/S2 disable; valid mapping for active members, no duplicate/released shared ownership. Negative coverage for noncontiguous/ineligible/span condition. Exact hardware path counts and 2T2T coexistence capability TBD.

### 4.4 Scenario #2 — Sequential UL CA to SRS CS (SC-02)

**Precondition [D]:** A+A. P and UL-capable S1 are configured and active for UL CA. S2 arrives as a DL SCell with SRS CS configuration, i.e., PUSCH-less SCell.

**Core operation [P]:**

1. Store S2 as configured PUSCH-less with SRS CS role. Do not treat an absence of PUSCH as absence of all UL transmission capability.
2. On S2 activation, evaluate SRS CS eligibility separately from UL CA. Keep P/S1 PUSCH configuration.
3. At an eligible SRS request, identify the requested target S2 and authorized source/donor context according to existing SRS CS policy. Check current peer/resource constraints and allowed transmission window.
4. Prepare required RF/BB switch mapping; apply switch only at the confirmed boundary; emit SRS on S2 via existing PHY mechanism. Restore valid baseline path/ownership at the required return point.
5. If S2 is deactivated or released, remove its future SRS eligibility; let an in-flight switch safely finish/cancel/restore according to existing contract. Leave P/S1 active.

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

The MSC labels are semantic steps, not new API/IPC names; switch and return ordering is subject to actual scheduler/hardware contract. Do not assume P or S1 is always the donor. The user-discussed behavior is SRS transmission on S2 without PUSCH.

### 4.5 Scenario #3 — Combined configuration (SC-03)

**Precondition [D]:** P active, A+A. UL S1 and PUSCH-less SRS CS S2 configured before activation, together or separately. Network may choose any valid sequence.

**Procedure [P]:** Parse each cell's role without relying on arrival order. For one multi-cell configuration update, derive relation decisions after evaluating the whole update (within existing transaction semantics). For separate updates, accept each valid intermediate state, reevaluate on the later event, and activate only configured/eligible cells. Process S1-first, S2-first, or a supported combined activation without incorrectly converting S2 to a PUSCH role. Preserve active intermediate state when a second activation arrives. Reconfirm resource constraints if a later state changes them.

| Step | S1-first path | S2-first path | Combined path (if supported by existing signaling) |
|---|---|---|---|
| Config | UL S1 configured → SRS S2 configured | SRS S2 configured → UL S1 configured | Both roles configured together |
| Activation | S1 active → S2 active | S2 active → S1 active | Both active in one supported operation |
| Convergence | P/S1 UL CA; S2 eligible for SRS CS, subject to capability | Same logical roles and eligible relationships | Same logical roles and eligible relationships |

Final logical role/eligibility should converge for equivalent final valid conditions; intermediate RF paths and SLO master may legitimately depend on history and allocation. Configuration and act order are independent axes (TC03). Do not invent signaling that permits simultaneous activation where unsupported.

### 4.6 Scenario #4 — Dual PUSCH-less SRS CS (SC-04)

**Precondition [D]:** A+A. P is active. S1 is configured and activated for SRS CS, then S2 is configured for SRS CS. Neither SCell has a PUSCH role. Combined or reversed incremental configuration is a candidate coverage extension; TC05 requires confirmation.

**Main procedure [P]:**

1. Maintain a candidate set keyed by cell identity, not a single overwritten SRS CS SCell variable. Eligibility is derived from lifecycle, SRS CS config and other applicable capability constraints.
2. After S2 activation, select the target of each eligible SRS request. If S1 and S2 requests overlap, resolve using the existing scheduler/conflict policy (TBD), not implicit simultaneous transmission or fixed index.
3. Track the applied/transitioning target separately from the configured target set. Preserve enough restore context to return to a still-valid source/mapping.
4. Remove only the deactivated cell from future eligibility. If it was the pending/current target, apply the safe cancel/finish/return policy at the allowed boundary. Do not invalidate the surviving eligible cell.
5. If both deactivate, no SCell remains eligible. If a cell reactivates, derive eligibility and path mapping afresh. If the return source is no longer valid, reconcile/recompute a legal return rather than restoring stale mapping.

| Event | S1 active | S2 active | Future eligible target set (if otherwise eligible) |
|---|---|---|---|
| Start P only | No | No | Empty |
| Configure and activate S1 | Yes | No | S1 |
| Configure S2 only | Yes | No | S1 |
| Activate S2 | Yes | Yes | S1, S2 |
| Deactivate S1 | No | Yes | S2 |
| Alternative: deactivate S2 first | Yes | No | S1 |
| Deactivate last | No | No | Empty |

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

**Critical tests:** S1-first and S2-first deactivation with no SRS in progress, during preparation, while target is applied, and during return. A deactivated peer must not cause the surviving configuration to be deleted. Expected exact cancellation/return timing TBD.

### 4.7 Scenario #5 — SLO Master lifecycle (SC-05)

**Precondition [D]:** C; n41 S1 and S2 satisfy confirmed SLO eligibility. Distinguish configured members, active eligible members and actual RF applied owner. The active master is a logical role; a hardware preparation owner before activation (if needed) is a different concept to be confirmed.

**Proposed selection policy:** Keep current active master if it is still eligible and the required configuration/resource policy permits retaining it. Otherwise choose the remaining eligible active member. If two candidates exist without an existing eligible master, use the validated initial selection/tie-break policy (TBD). If no eligible active member exists, clear the active master; actual LO hold/release timing follows the RF contract. Do not equate master with PCell or SCell index.

| Transition (both configured and SLO eligible unless stated) | Before | Trigger | Proposed result |
|---|---|---|---|
| M1 | No active master | S1 activates first | Master S1 (candidate policy) |
| M2 | No active master | S2 activates first | Master S2 (candidate policy) |
| M3 | Master S1 | S2 activates | Retain S1 if valid (candidate policy) |
| M4 | Master S2 | S1 activates | Retain S2 if valid (candidate policy) |
| M5 | Master S1, S2 eligible/active | S1 deactivates or loses eligibility | Transfer to S2 [D] |
| M6 | Master S2, S1 eligible/active | S2 deactivates or loses eligibility | Transfer to S1 [D/P for non-deact] |
| M7 | Master S1 or S2, peer inactive | Last eligible member deactivates | No active master [P] |
| M8 | Master unchanged eligible | Non-master deactivates | Keep master; remove peer's active membership [P] |
| M9 | No master; both become eligible in same operation | Group activation | Tie-break TBD |
| M10 | Existing group | Frequency/BW/role changes invalidate group | Recompute/dissolve; validate independent resource handling before apply [P/TBD] |

**Transfer procedure [P]:**

1. Detect removal/loss of eligibility of the current master; compute surviving members from the latest valid cell state.
2. Identify new eligible owner, affected mappings, users and current RF/PHY state. Validate allocation and safe apply boundary with resource/HAL owner.
3. Coordinate switching/shared-LO reconfiguration and removal of old owner's active reference. **The parenthesised alternatives are two physically different operations with different acceptance criteria and must be distinguished.** [P/TBD]
   - **T-A — bookkeeping transfer.** The shared LO frequency and configuration are unchanged; only ownership records and references move. UL transmission of the surviving cell is not interrupted. The residual risks are stale references and duplicated ownership, covered by I2 and I6.
   - **T-B — reconfiguring transfer.** A retune, release/reallocate or other RF reconfiguration is involved, so UL transmission of the surviving cell is actually interrupted. The permitted interruption window, higher-layer impact and resumption condition then become acceptance criteria of FR-07.
   Which case applies depends on the RF/hardware contract and is resolved by OI12. Until it is resolved, assume T-B and report the possible interruption. Do not use a single undifferentiated "transfer succeeded" verdict for both cases.
4. Reconcile actual ownership only after required completion. Do not release a shared LO still needed by the surviving cell. Do not report the new master applied until the corresponding RF/PHY state is valid.
5. If transfer cannot complete, do not claim successful continuity; follow validated recovery/defer/reconciliation. No source-confirmed rollback protocol is assumed.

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

Tie-break, treatment of SLO group before both members active, retention/calibration conditions, RF resource release and exact error transitions are open. UL continuity of the surviving cell during transfer (T-A versus T-B) is likewise open and is tracked as OI12. This is not an instruction to physically switch the LO between arbitrary RF paths.

### 4.8 Scenario #6 — UL 2CC regression (SC-06)

Repeat the current supported two-cell UL CA, UL Tx Switching and SRS CS procedures as applicable, without a third configured cell. Compare cell lifecycle, RF/BB path mapping, command/confirmation sequence and actual UL behavior with a captured baseline. Also test transition from a valid three-cell state to a valid two-cell state following SCell deactivation/release, then re-add the third cell. These are proposed functional tests; no measurements or execution results have been obtained.

## 5. Design Descriptions (Optional)

### Module #1 — L1C (Controller / Tx Manager)

#### 5.1.1 Overview / Changes

Extend existing per-cell management to derive relationship-level decisions, without requiring a standalone new module. Front coordinates allocation/configuration; TxCfgMngr is the historical per-cell configuration anchor; TxCmdMngr builds existing commands. The actual ownership of SLO and SRS CS behavior must be inspected (OI01). [H/P]

#### 5.1.2 Structure

Historical v5.0: L1C Controller (BCH, Front, DRX) + Tx Manager (TxCfgMngr, TxCmdMngr), with MRA allocation. Proposed logical responsibility clusters: lifecycle/role normalization, affected-set growth, SLO selection, SRS CS target evaluation, RF/BB mapping validation, apply coordination. Place them in verified existing modules after source review rather than inventing classes.

#### 5.1.3 Procedure / Behavior

| Event | Logical update | Apply boundary / guard |
|---|---|---|
| Cell config or reconfig | Update identity/role, frequencies, relations; derive candidate affected set | Do not implicitly activate; config acceptance alone not path apply |
| Activation | Mark requested transition; validate eligible roles/group/master and RF/BB mapping | Reconcile active path when required procedure succeeds |
| Deactivation | Remove future target eligibility, recalc group/master, preserve remaining cells | Handle in-flight switch and shared resources before release |
| Release | Remove configuration and references once lifecycle/resource cleanup permits | No stale group, pending target, old owner or reusable index references |
| SRS request | Select eligible target, donor and valid switching window | Apply only authorized window and resource state; restore/reconcile |
| Resource change (e.g. existing peer interactions) | Re-evaluate affected valid relationships and mappings | Follow existing resource ownership/priority policy, not a newly invented policy |
| Confirmation / error | Match current pending operation/affected identity; reconcile result | Stale/unknown/partial result cannot mark unrelated operation successful |

**Proposed conceptual algorithm:**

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

The affected relationship closure includes every cell and resource coupled to the event, not all three cells indiscriminately. When operations overlap, use the existing task/serialization mechanism if adequate; a transient pending operation or version/correlation token is a proposal only. Do not separate permanent allocation and configuration DB snapshots (historical latest-state-only direction).

#### 5.1.4 Interface

| Information / boundary | Reference from history | UL 3CC need / status |
|---|---|---|
| Configuration and lifecycle request | PATH_CONFIG_REQ/CNF, SCELL_STATUS_IND, SCELL_CONFIG_REQ | Confirm actual cell identity, batch semantics, lifecycle and UL role representation |
| RF/BB allocation | Front → Allocator (MRA), observer update | Confirm affected-resource extent, synchronous/asynchronous result, failure contract |
| Tx update / command preparation | TxOnOff API, TxCfgMngr → TxCmdMngr | Confirm actual owner/entry points; derive coherent mapping for affected relations |
| L1C → HAL | TX_ONOFF_CMD with nr_txpath_map_t (historical) | Confirm actual payload cell/group/path identity, role representation and capacity |
| SCell apply | SCELL_ACTDEACT_CMD → HAL/PHY | Confirm cell-specific versus grouped apply, ordering, completion correlation |
| SRS CS | No exact historical message established for these cases | Identify existing trigger, target/donor indication and timing/return contract |
| SLO master transfer | No exact historical message established for these cases | Identify owner, resource update and required RF/PHY ordering |

The identifiers above are historical document references; no new named API, field, enum or IPC is being mandated.

#### 5.1.5 Data Structure

Historical v5.0 proposed TxCfgInfoDb keyed by scell_idx with TxCfgInfoNr_t as per-cell configuration; TxCellInfo carries frequency/SLO info, TxPathMap carries path mapping, IsPcell/IsSlo and TxMode summarize roles/mode. RF paths and layer mapping were generalized for 4Tx/Rank-4 in that document. [H] This HLD reuses the **concept**, not the unverified binary layout or independent Rank-4 features. Check existing field semantics, bounds, lifetime and indexing. Do not conflate carrier count, RF path count and UL rank.

| Logical object (concept, not a type declaration) | Information needed | Historical anchor / proposal |
|---|---|---|
| Per-cell context (P, S1, S2) | Stable cell identity, band/frequency/BW, configured lifecycle, desired role, active eligibility, valid allocation/mapping reference | TxCfgInfoDb / TxCfgInfoNr_t / TxCellInfo [H]; role fields [TBD] |
| SLO relationship | Candidate configured members, active eligible members, master identity (optional), capability result, shared resource reference | TxSloInfo / IsSlo as reference [H]; group ownership [P/TBD] |
| UL Tx Switching relationship | Configured pair/combination (P/S2 in SC-01), eligibility, applied allocation reference | Existing owner/structure [TBD] |
| SRS CS relationship | Per-cell eligibility, candidate target set, selected/pending/applied target, permitted donor/restore context | Existing owner/structure [TBD]; multi-target logical model [P] |
| RF/BB/PHY mapping | Per-cell and per-layer mapping, physical path IDs, shared ownership, applied resource references | TxPathMap / nr_txpath_map_t [H]; actual capacities [TBD] |
| Transient apply context | Affected identities, pending action and expected completion; enough state to reconcile partial application | [P/TBD]; no permanent duplicate DB |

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

Configured/derived/applied states represent distinct semantics, not three independently maintained versions of the same allocation. Avoid duplicated master or target authority across modules. Do not use historical example scell_idx values as protocol guarantees.

**The location of shared-resource consumer tracking must be fixed.** Invariant I4 (do not release a resource still needed by a valid surviving consumer) can only be enforced and verified once it is defined who counts the valid users of a shared resource such as an LO. Candidates are (a) reference management inside the allocator (MRA), (b) a user list held by the L1C SLO relationship object, or (c) derivation from HAL applied state. MRA internals are outside this HLD, so if (a) is chosen, I4 becomes an MRA contract that must be confirmed with that owner rather than designed here. Until this is fixed, I4 is a stated rule without an enforcement point, and the "surviving cell preserved" oracle of TC06/TC07 has no defined observation. OI11. [P/TBD]

#### 5.1.6 Rule / Policy / State

| Lifecycle (logical) | Configured? | Committed active? | Eligibility implication |
|---|---|---|---|
| Absent / Released | No | No | No SRS/PUSCH/master candidate |
| Configured inactive | Yes | No | Possible configured relationship only |
| Activating (pending) | Yes | Not yet established | Candidate evaluation; actual apply eligibility subject to existing rules |
| Active | Yes | Yes | Eligible if role/capability/resource permit |
| Deactivating (pending) | Yes | Transitioning | Remove new requests; safely reconcile in-flight resources |
| Configured inactive after deact | Yes | No | Retain configuration; no active eligibility |

State names are conceptual; actual existing state machine and timing definitions TBD. Invalid order (e.g., activation before configuration) is handled according to existing protocol; do not silently create eligibility. For legal permutations, maintain independent cell identities. Required functional invariants:

- I1 — A new SRS/PUSCH operation targets only an eligible cell; never derive PUSCH permission for a PUSCH-less SCell.
- I2 — SLO active master refers to an eligible active member once the transition is reconciled; no active master if none eligible.
- I3 — Group membership and 2T2T/SRS CS relations are not interchangeable.
- I4 — Never release an RF resource still required by a valid surviving consumer.
- I5 — Applied RF/BB/PHY mapping corresponds to the reconciled operation; do not report success from configuration alone.
- I6 — Remove stale cell/target/master references on deactivation/release; preserve unaffected valid state.
- I7 — Restore SRS switch paths only with a still-valid restore context.
- I8 — Existing valid two-cell path behavior is preserved (compare against measured baseline).
- I9 — In the currently supported combinations, an SLO group (C) and an SRS CS eligible set (A+A) do not hold at the same time; the two relationships never interact by construction. If a combination requiring both is introduced, the crossing scenarios and tests are defined before the design is extended. [P]

#### 5.1.7 Constraints / Notes

140 MHz eligibility formula, RF path allocation/coexistence, source-owner placement, initial master priority, allowed event batching and SRS timing are unresolved. Confirm interaction with existing multi-RAT/Dual SIM resource mechanisms; no new arbitration priority is assumed.

#### 5.1.8 Verification Point

Observe accepted cell role/lifecycle, candidate and applied relationship sets, master change cause, affected allocation/mapping, command generation reason and actual completion. Prefer existing logging and trace hooks; names TBD. Cover TC01–11 and added candidate tests in Appendix B.

### Module #2 — HAL (RfProc / PHY Interface)

#### 5.2.1 Overview / Changes

Reuse the historical RF and PHY boundary. HAL applies validated logical mapping to RF and PHY, including shared-resource handover and SRS switching only if the existing supported hardware/interface contract permits. Do not duplicate L1C relationship policy in HAL unless existing ownership requires it.

#### 5.2.2 Structure

Historical anchors: HAL RfProc, RF DRV, PHY Interface; actual SLO-control or SRS CS-specific components TBD. Confirm whether group/owner identity is conveyed directly or derivable from existing mapping. Maintain the actual path state and required completion information in the verified owning layer.

#### 5.2.3 Procedure / Behavior

| Operation | Proposed HAL behavior / verification |
|---|---|
| Normal act/deact | Interpret authorized mapping and apply existing RF/PHY procedure; correlate result to correct cell |
| SLO addition | Validate required shared resource change; keep valid existing consumer(s); avoid treating two n41 members as two independent LO release operations |
| SLO master transfer | Safely transfer/reconfigure ownership as supported; preserve survivor; semantic success only when actual RF/PHY mapping valid |
| SRS CS switch | Apply target mapping within existing authorized timing and RF/BB constraints; do not assume new hardware concurrency |
| SRS return | Restore only valid authorized mapping; if lifecycle/resource state changed, reconcile with owner |
| Resource/IPC failure | Surface actual result (success, no apply, partial/unknown as contract permits); do not infer success from command submission |

Existing v5.0 normal SCell flow separates SCELL_ACTDEACT_REQ/CNF (activation configuration) from TX_SWAP_REQ (actual path apply). [H] Whether it supports group updates, what confirmations establish path apply, and how SRS CS/master transfer fit remain TBD. Exact HAL command sequencing, retry, timeout and release/retune policy are not specified until owner review.

#### 5.2.4 Interface

Historical reference identifiers: TX_ONOFF_CMD, RF_Set_Tx, TX_SWAP_REQ, SCELL_ACTDEACT_CMD, SCELL_ACTDEACT_REQ, SCELL_ACTDEACT_CNF; TxPathMap_t/nr_txpath_map_t mapping. Confirm actual structure names and schemas, cardinality, cell identity, RF path encoding, ownership representation, ordering, compatibility, and whether new fields are truly necessary. Existing normal flow is not evidence of an SRS-specific confirmation or a SLO handover IPC.

#### 5.2.5 Data Structure

Required semantics: cell/path mapping, shared-resource consumer relationship (where owned), current actual RF/PHY apply state, pending completion context and safe return mapping for SRS switching. Reuse verified existing structures. Historical per-layer layout supports broader 4Tx/Rank-4 design; UL 3CC only requires the verified path capacity and structure compatible with supported combinations. No ABI changes proposed without evidence.

#### 5.2.6 Rule / Policy / State

Do not release shared resources merely because one member deactivates. Do not commit a master switch based only on a request. Do not activate a PUSCH path on a PUSCH-less SCell. For stale/late confirmations, reconcile using actual protocol correlation; for partial apply, identify actual RF/PHY state before any rollback. A transition must not silently leave L1C and HAL/PHY with conflicting ownership.

#### 5.2.7 Constraints / Notes

Exact RF_Set_Tx call shape, LO calibration/retune, switching guard time, SRS occasion timing, confirmation semantics, and RF/PHY fail-safe behavior need verification from approved code and hardware/interface specification. No invented numeric timing or retry count.

#### 5.2.8 Verification Point

Capture RF mapping and LO ownership (if observable), existing command payload fields, activation confirmation and actual path apply, SRS target/donor/return result, and survivor path validity. Compare the outcome to the cell/relationship state. Execution and instrumentation availability TBD.

## Appendix A. Historical Design Review and Reuse

| Ref | Reviewed source | Finding | Adopted in v0.2 / limitation |
|---|---|---|---|
| H1 | Common_UL_Data_Structure_4Tx_HLD_v0_1.md (2026-05-30) | Move away from hard-coded P/SCell and restricted path mapping; early common UL representation | Cell-centric design; historical draft, not operative code |
| H2 | Common_UL_Data_Structure_UL3CC_4Tx_Rank4_HLD_v0_3_FULL.txt (2026-05-30) | Allocation vs Configuration, ObserverDB/latest state, normal SCell request/CNF/apply distinction | Separate config and actual apply; use later v5 mapping refinement, not older array layout |
| H3 | 4TX_HLD_v3_0.txt (2026-06-02) | L1C/HAL common UL structure, per-cell store and per-layer mapping; SLO-related fields | Historical basis for architecture / states; v5 supersedes overlapping text |
| H4 | 4TX_HLD_v5_0_EN.txt (2026-06-03) | Integrated PCell/SCell MSC, Front/MRA/ObserverDB, TxCfg/TxCmd/HAL roles, latest state, layer-based representation | Primary historical design anchor; limits to UL 3CC behavior, no independent Rank-4 design |
| H5 | txswitch_transfer_pack_full.txt (periodic Tx switching v2.8.0 design history) | Evaluate/resolve/apply separation and peer-resource arbitration checkpoints | Conceptual reuse only; periodic antenna/DAC switching is distinct from 2T2T and SRS CS |
| H6 | block_hld_txswitchmngr_20260719_2214_KST.md (generated baseline) | Historical analysis records periodic intent, peer checks and decision store; flow artifacts absent, apply/IPC policy not confirmed | Do not infer actual RF/HAL application or current completeness; verify existing owner |
| B1 | CoWork UL_3CC_HLD_v0.1.md and working FR/TC/decisions/open issues (2026-12-19) | Six scenarios, eight FRs and initial open points | Preserve IDs, scope and original files |
| D1 | User design discussion (December) | C/SLO correction, 2T2T start order, A+A SRS CS roles, arbitrary deactivation and master mobility | Primary requirement evidence; not formal SRS approval |

### Historical-to-current scope crosswalk

| June v5 FR (historical IDs) | Relevant December working FR | Treatment |
|---|---|---|
| H4 FR-01 common data structure for 4Tx | FR-01–07 | Reuse per-cell/path representation concept; 4Tx-specific changes out of scope |
| H4 FR-02 UL 3CC configuration/activation | FR-01–05, 07 | Extend with independent lifecycle/order and relationship semantics |
| H4 FR-03 RF/BB allocation | FR-01–07 | Evaluate affected group/pair, resource ownership and return mapping |
| H4 FR-04 RF Tx control / PHY path delivery | FR-01–07 | Preserve existing contract; determine additional behavior by source |
| Historical regression principle | FR-08 | Proposed functional regression, no NFR detail |

Key gap: the historical common structure describes general multi-SCell configuration and path mapping. It does not fully determine the scenario-specific SLO master policy, SRS CS multi-target selection, in-flight deactivation, or supported 2T2T/SLO coexistence. These are the substantive new review areas. Historical source files and the official templates have not been edited.

## Appendix B. Verification Matrix

All tests **NOT RUN**. Original TC01–TC11 retained with expanded cases. Letters and TC12–16 are proposed refinements, not approved tests. For every case, observe role/lifecycle, configured vs eligible vs applied membership, RF/BB mapping, current master or SRS target, and expected command/confirmation semantics where applicable. Exact trace names and timing await OI01/OI04/OI08/OI09. **OI08 (instrumentation and data structures) is a prerequisite for finalising this matrix, not a parallel activity.** TC13 and TC14 in particular are tests whose content is the observation itself, so they cannot be designed before the observation means exist. Any expected oracle whose observation means is undecided is marked `observation TBD` and excluded from execution scope.

| TC | Combination / precondition and event | Expected design oracle | FR / status |
|---|---|---|---|
| TC01-a | C: P/S2 2T2T active; configure S1 only | S1 configured; eligible SLO candidate if capability; no uncommanded activation | 01,06 / discussed |
| TC01-b | C: Activate S1 after config | Valid S1/S2 group and active master; P/S2 valid pair preserved when supported | 01,06 / master priority TBD |
| TC01-c | C: Deact then react S1 | Surviving P/S2 valid; group reapplied from current state | 01,06 / proposed |
| TC01-d | C: Ineligible frequency/span/capability | No unsupported SLO apply; existing invalid/nonsharing policy used | 06 / oracle detail TBD |
| TC02-a | A+A: P/S1 active UL CA; configure S2 SRS CS | S2 role PUSCH-less; P/S1 unchanged | 02 / discussed |
| TC02-b | Activate S2 | Eligible SRS target only, subject to capability | 02 / discussed |
| TC02-c | Request SRS on S2 then return | Correct target/donor and authorized return; no PUSCH S2 | 02 / timing TBD |
| TC02-d | Deact/release S2 | Remove eligibility; P/S1 retained; safe return if needed | 02 / proposed |
| TC03-a–i | A+A: 3 config orders (S1→S2, S2→S1, combined) × 3 activation orders (S1→S2, S2→S1, combined) | Same logical role/eligibility at equivalent valid final state; correct intermediate state; combined only where signaling allows | 03 / legal combinations to confirm |
| TC04-a | A+A: S1 SRS CS active; configure S2 | S1 remains eligible, S2 does not become active from config | 04 / discussed |
| TC04-b | Activate S2; request SRS for S1 and S2 in separate occasions, both orders | Both eligible targets selectable; valid switch/return on each | 04 / timing TBD |
| TC04-c | A+A: reverse incremental addition (S2 first) | Symmetric logical eligibility if valid | 04 / proposed |
| TC05 | A+A: configure both SRS CS cells before activation; legal orders | Candidate: independent roles and eligible set | 04 / requirement confirmation |
| TC06 | Both SRS CS active; S1 deact | S1 removed; S2 remains eligible and usable | 05 / discussed |
| TC07 | Both SRS CS active; S2 deact | S2 removed; S1 remains eligible and usable | 05 / discussed |
| TC08-a/b | Both deact: S1→S2 and S2→S1 | No deactivated target remains; last removal clears eligible set | 05 / discussed |
| TC08-c | Re-activate either after both deact | Eligibility rederived; no stale restore/target | 05 / proposed |
| TC09-a–i | C: legal config and act order cross-product (same 3×3 as TC03) | SLO eligibility and valid master; initial priority/tie-break TBD | 06,07 / discussed |
| TC09-j | C: 140 MHz condition — below/at/above approved boundary and noncontiguous candidate | Eligibility per confirmed RF formula; no unsupported sharing | 06 / formula and values TBD |
| TC10-a | Current master S1; S2 active eligible; deactivate S1 | Transfer to S2; preserve surviving LO consumer | 07 / discussed |
| TC10-b | Current master S2; S1 active eligible; deactivate S2 | Transfer to S1; preserve survivor | 07 / discussed |
| TC10-c | Deactivate non-master, then last master | Master retained while valid; clear active master when none remain | 07 / proposed |
| TC10-d | Re-add previous master after transfer | Valid master selection per approved policy; no stale reference | 07 / proposed |
| TC10-e | Reconfig invalidates SLO or allocation changes | Recompute/dissolve safely; exact fallback TBD | 06,07 / proposed |
| TC10-f | Measure UL continuity of the surviving cell during SLO master transfer | T-A: zero interruption. T-B: measured interruption within the approved window. While the case is undecided, report as possibly interrupting | 07 / proposed, OI12 |
| TC11-a | Existing valid P+SCell UL CA without third cell | Match measured baseline | 08 / proposed |
| TC11-b | Existing valid 2CC UL Tx Switching and SRS CS, as supported | Match measured baseline and correct path mapping | 08 / proposed |
| TC11-c | 3-cell → 2-cell → 3-cell | Preserve survivor and rederive roles/group on re-add | 05,07,08 / proposed |
| TC12 | TC06/07 while target idle, pending, applied or returning; repeat both peer/target removals | No new SRS on deactivated cell; survivor retained; safe in-flight resolution | 04,05 / proposed, contract TBD |
| TC13 | Deactivation arrives during SLO transfer, duplicate or late completion | Do not commit obsolete owner; reconcile actual state | 07 / proposed, contract TBD |
| TC14 | Allocation failure, partial RF/PHY apply, missing/invalid completion | No false success; legal recovery/reconcile; preserve valid survivor where possible | 01–07 / proposed, contract TBD |
| TC15 | Conflicting SRS requests or resource contention with existing partner | Follow approved arbitration; no assumption of simultaneous SRS | 04,05 / proposed, policy TBD |
| TC16 | Release and re-add same cell index, role reconfiguration, invalid lifecycle event | No stale identity/role/mapping; existing protocol handles invalid transition | 01–07 / proposed |

## Appendix C. Open Issues and Review Gates

| ID | Priority | Decision or evidence required | Suggested owner / closure |
|---|---|---|---|
| OI01 | P0 | Verify actual UL 2CC/3CC code architecture, symbols and ownership; where SLO and SRS CS live | L1C/HAL source inspection: module, file/function, current call flow |
| OI02 | P0 | Approve initial SLO master, tie-break and owner-retain behavior on add/re-add | L1 design/RF owner: approved transition table including both directions |
| OI03 | P0 | Confirm 140 MHz formula, supported contiguous frequencies, RF capability and 2T2T/SLO coexistence | RF/MRA capability matrix and examples |
| OI04 | P0 | Exact RF/PHY apply/release order, completion, partial/failure/recovery / serialization for group changes | HAL/RF/PHY owner: interface and timing MSC |
| OI05 | P1 | Confirm dual SRS CS combined configuration and reversed addition requirement | Feature owner: FR-04 scope / TC05 |
| OI06 | P1 | Legal configuration/activation permutations; grouped-event semantics and invalid transition handling | Lifecycle owner: signaling/implementation contract |
| OI07 | P1 | Formal SRS approval; proposed FR-08 regression baseline | Feature owner: approved FR matrix |
| OI08 | P1 | Actual per-cell/group data structure, mapping fields, capacities, instrumentation | L1C/HAL: code/ABI review and trace points |
| OI09 | P0 | SRS CS donor selection, two-target conflict priority, switch/return timing, deact while switching | Existing SRS CS/PHY/RF owner: signed-off procedure/MSC |
| OI10 | P1 | Historical periodic TxSwitchMngr applicability; avoid duplicate policy and ownership | Source owner: confirmed overlap or exclusion |
| OI11 | P0 | Where shared RF resource (for example LO) consumers are tracked, and therefore where I4 is enforced and observed | Allocator/L1C owner: tracking authority and observation method |
| OI12 | P0 | UL continuity of SLO master transfer: whether T-A (bookkeeping, uninterrupted) or T-B (reconfiguring, interrupted) applies, and the permitted interruption window for T-B | RF/HAL owner: actual LO handling sequence and interruption measurement |

**Recommended review order (revised in v0.3):** 1) **inspect ownership in the approved existing L1C/HAL source (OI01)** — DD09, DD12 and 3.5 all make placement and "retain the existing eligible owner" conditional on what the current source actually owns, so this must precede the decisions below; 2) approve case and band matrix; 3) decide initial master/retain rules (OI02); 4) validate RF capability and the 2T2T/SLO relationship (OI03); 5) inspect SRS CS switching/return and resource interfaces (OI04/OI09), and settle master-transfer continuity (OI12) and shared-resource tracking (OI11); 6) fix instrumentation (OI08), then revise MSC/state/detail and execute verification. Duplicated mechanisms or unsupported combinations must be corrected before implementation. In v0.2 source inspection was step 5, after decisions that depend on it; that ordering is corrected here.

| Review dimension | Status | Reason |
|---|---|---|
| Requirement coverage | PASS (draft mapping only) | FR-01–08 all mapped to SC and tests |
| Template structure | PASS (based on verified v0.1 headings) | Chapters 1–5 preserved; appendices separate |
| Design consistency | TBD | Hardware eligibility, initial master and SRS timing not approved |
| Interface consistency / implementation feasibility | TBD | Current source/ABI/hardware contract not inspected |
| Backward compatibility / validation | TBD | No baseline measurement or test execution |
| Shared resource and continuity | TBD | I4 enforcement point (OI11) and master-transfer UL continuity (OI12) undecided |
| NFR detailed review | N/A for this revision | Deferred by user direction; not a template deletion |

**End of review draft.** v0.3 applies an independent document review of v0.2 and claims no implementation, formal approval, host action, or new external publication. The v0.2 originals (EN and KO) are retained unmodified. The review that produced these changes was document-only: no production source, RF capability matrix, PHY IPC schema or execution trace was obtained, so OI11 and OI12 are recorded as explicit open decisions rather than resolved here.
