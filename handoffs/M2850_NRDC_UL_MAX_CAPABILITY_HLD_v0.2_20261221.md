# M2850 NR-DC UL Max Capability — High-Level Design

| Field | Value |
|---|---|
| Document Version | v0.2 |
| Date | 2026-12-21 KST |
| Status | Initial Draft Release — Technical Review Pending |
| Basis | Design discussion through 2026-12-21 |
| Official HLD template compliance | TBD (template not verified) |
| Source-code validation | TBD (code not inspected) |

> Design-discussion facts below are not source-code-verified. This is a document draft release, not a production software release. NFR details are excluded from this draft without changing the official template.

## 1. Background

### 1.1 Objective
Support M2850 NR-DC UL maximum capability: MCG FR1 1CC with up to 2 UL layers, and SCG FR2 4CC with up to 2 UL layers per CC. Hardware capability and architecture statements require platform-spec verification.

### 1.2 Hardware context
The discussed legacy architecture uses Main/Sub cores with five modulator indices per core. M2850 uses global `mod_idx` 0–9. Legacy FR1 Rank 2 did not execute the SCG-triggered dual-modulator relocation described here. M2850 can allocate FR1 Rank 2 to `mod_idx` 4 and 9 during SCG operation.

## 2. General Description

### 2.1 Allocation policy

| Scenario | FR1 rank | Before | After | Change type |
|---|---:|---|---|---|
| FR1 standalone | 1 | — | 0 | Initial allocation |
| FR1 standalone | 2 | — | 0,1 | Initial allocation |
| SCG Resume | 1 | 0 | 4 | Mode 4 |
| SCG Resume | 2 | 0,1 | 4,9 | Mode 4 |
| SCG Suspend | 1 | 4 | 0 | Mode 4 |
| SCG Suspend | 2 | 4,9 | 0,1 | Mode 4 |
| SCG active Rank 1→2 | 2 | 4 | 4,9 | 2TX ADD |
| SCG active Rank 2→1 | 1 | 4,9 | 4 | 2TX SUB |

SCG Resume relocates FR1 Rank 1 from 0 to 4 even when FR2's final UL configuration is unknown. During SCG-active rank changes, retain mod_idx 4 and add or remove mod_idx 9.

## 3. Architecture

### 3.1 Module responsibilities

| Module | Responsibility |
|---|---|
| RRM | SCG Resume/Suspend trigger |
| BCH Controller | Handle SCG and network UL rank configuration; issue path configuration; update NR DB; initiate TX mode change |
| Front Controller | Process PATH_CONFIG_REQ, coordinate MRA, return PATH_CONFIG_CNF |
| MRA | Allocate/reallocate BB TX resource |
| NR DB | Store updated BB TX resource |
| HAL RF Procedure | Execute Mode 4 or legacy Rank Change procedure |
| PHY TX | Process TX Suspend, UL Activation and TX Resume IPC for Mode 4 |

### 3.2 Architecture
```mermaid
flowchart TD
    RRM[RRM / Network Configuration] --> BCH[BCH Controller]
    BCH -->|PATH_CONFIG_REQ| FC[Front Controller]
    FC <--> MRA[MRA BB Resource Allocation]
    FC -->|PATH_CONFIG_CNF| BCH
    BCH --> DB[NR DB Update]
    BCH -->|TX_MODE_CHANGE_NR CMD| HAL[HAL RF Procedure]
    HAL <--> PHY[PHY TX]
    HAL -->|CMD Confirm| BCH
```

## 4. Operation Scenarios

### SC-01 — SCG Resume, FR1 Rank 1
BCH receives SCG Resume; sends PATH_CONFIG_REQ with FR1 rank and SCG cause; MRA reallocates 0→4; Front returns PATH_CONFIG_CNF; BCH stores BB resource in NR DB and issues TX_MODE_CHANGE_NR CMD with Mode 4.

### SC-02 — SCG Resume, FR1 Rank 2
Same control path as SC-01, with allocation (0,1)→(4,9). This is the M2850 Rank 2 relocation extension.

### SC-03 — SCG Suspend, FR1 Rank 1
BCH receives SCG_SUSPEND_REQ; MRA restores 4→0; BCH invokes Mode 4.

### SC-04 — SCG Suspend, FR1 Rank 2
Same path as SC-03, restoring (4,9)→(0,1).

### Common MSC — Mode 4 SCG Resume/Suspend
```mermaid
sequenceDiagram
    participant RRM
    participant BCH as BCH Controller
    participant FC as Front Controller
    participant MRA
    participant HAL as HAL RF Procedure
    participant PHY as PHY TX
    RRM->>BCH: SCG Resume / SCG_SUSPEND_REQ
    BCH->>FC: PATH_CONFIG_REQ (rank, cause)
    FC->>MRA: Allocate BB resource
    MRA-->>FC: Reallocated BB resource
    FC-->>BCH: PATH_CONFIG_CNF (BB resource)
    Note over BCH: Store BB resource in NR DB
    BCH->>HAL: TX_MODE_CHANGE_NR CMD (Mode 4, BB resource)
    HAL->>PHY: PHY TX Suspend REQ IPC
    PHY-->>HAL: TX Suspend CNF IPC
    HAL->>PHY: UL Activation IND IPC (updated BB TX resource)
    HAL->>PHY: TX Resume IND IPC
    HAL-->>BCH: CMD Confirm
```

### SC-05 — SCG Active FR1 Rank 1→2
Network UL layer changes to 2. BCH sends PATH_CONFIG_REQ. MRA retains mod_idx 4 and adds 9. BCH sends TX_MODE_CHANGE_NR CMD with **2TX ADD**, reusing the legacy Rank Change procedure, **not Mode 4**.

### SC-06 — SCG Active FR1 Rank 2→1
BCH requests updated allocation; MRA retains mod_idx 4 and releases 9. BCH sends TX_MODE_CHANGE_NR CMD with **2TX SUB**, reusing the legacy Rank Change procedure.

### Common MSC — Rank Change
```mermaid
sequenceDiagram
    participant BCH as BCH Controller
    participant FC as Front Controller
    participant MRA
    participant HAL as HAL RF Procedure
    Note over BCH: Network changes FR1 UL rank with SCG active
    BCH->>FC: PATH_CONFIG_REQ (target rank)
    FC->>MRA: Allocate/release BB resource
    alt Rank 1 to 2
        Note over MRA: Keep 4; add 9
    else Rank 2 to 1
        Note over MRA: Keep 4; release 9
    end
    MRA-->>FC: Updated BB resource
    FC-->>BCH: PATH_CONFIG_CNF
    Note over BCH: NR DB update (verify common path)
    BCH->>HAL: TX_MODE_CHANGE_NR CMD (2TX ADD / 2TX SUB)
    Note over HAL: Legacy Rank Change IPC sequence TBD
    HAL-->>BCH: CMD Confirm (verify Rank Change path)
```

## 5. Design Descriptions of Module

### 5.1 BCH Controller
For SCG Resume/Suspend, pass FR1 rank and SCG cause to Front via PATH_CONFIG_REQ; for Rank Change pass the target UL rank. Receive PATH_CONFIG_CNF, store updated resource in NR DB, and issue TX_MODE_CHANGE_NR CMD with Mode 4, 2TX ADD or 2TX SUB. Rank Change NR DB/confirm details require code verification.

### 5.2 Front Controller / MRA
Map SCG state and FR1 rank to mod_idx allocation; preserve mod_idx 4 during SCG-active Rank Change. Preserve legacy platform behavior. Allocation ownership, concurrency, failure and rollback remain TBD.

### 5.3 Data and Interfaces
Verify that PATH_CONFIG_REQ represents rank and SCG cause, PATH_CONFIG_CNF and TX_MODE_CHANGE_NR CMD carry mod_idx 9, and NR DB/MRA/HAL/PHY handle global indices 0–9 without old per-core assumptions. Exact field names, structs and enums are TBD.

### 5.4 HAL RF Procedure
**Mode 4:** TX Suspend REQ → TX Suspend CNF → UL Activation IND (updated BB resource) → TX Resume IND → CMD Confirm.

**Rank Change:** Reuse legacy 2TX ADD/SUB procedure. Do not infer Mode 4 IPC ordering; actual Rank Change IPC sequence TBD.

## 6. Verification Plan

| ID | Scenario | Expected |
|---|---|---|
| TC-01 | Rank 1 Resume | 0→4, Mode 4 |
| TC-02 | Rank 2 Resume | 0,1→4,9, Mode 4 |
| TC-03 | Rank 1 Suspend | 4→0, Mode 4 |
| TC-04 | Rank 2 Suspend | 4,9→0,1, Mode 4 |
| TC-05 | SCG-active Rank 1→2 | 4→4,9, 2TX ADD |
| TC-06 | SCG-active Rank 2→1 | 4,9→4, 2TX SUB |
| TC-07 | Repeated transitions | No leak/duplicate resource |
| TC-08 | Legacy regression | Legacy behavior preserved |
| TC-09 | Resource consistency | MRA/NR DB/HAL/PHY consistent |
| TC-10 | Concurrent SCG/Rank Change | TBD |
| TC-11 | Failure and timeout | TBD |

## 7. Open Issues

| ID | Status | Item |
|---|---|---|
| OI-01 | TBD | Official HLD template/guideline alignment |
| OI-02 | TBD | Actual source-code messages, fields and enum names |
| OI-03 | TBD | Rank Change HAL IPC sequence |
| OI-04 | TBD | Concurrent SCG and Rank Change priority |
| OI-05 | TBD | Allocation/reconfiguration failure recovery |
| OI-06 | TBD | Global mod_idx range/bitmap consistency |
| OI-07 | TBD | Rank Change with SCG inactive |
| OI-08 | TBD | Hardware capability and legacy behavior verification |

## 8. Change History

| Version | Date | Summary |
|---|---|---|
| v0.1 | 2026-12-21 | SCG Resume/Suspend initial HLD draft |
| v0.2 | 2026-12-21 | Add SCG-active Rank Change 2TX ADD/SUB, MSC and validation |

SRS FR IDs have not been provided; FR → HLD → Module → Scenario → Verification mapping remains TBD.
