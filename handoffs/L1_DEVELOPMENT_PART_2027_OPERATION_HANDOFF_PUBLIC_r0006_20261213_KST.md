# Development Team Operations Agent — public architecture handoff r0006

- Revision: r0006, 2026-12-13 KST
- Status: PROPOSED / HOST_G0_REQUIRED / implementation and independent review NOT_RUN.
- Public derivative only. This document intentionally omits personnel, organization-specific requirements, product identifiers, internal targets, evaluation information, internal system identifiers and internal work evidence. The authorized internal r0006 must be delivered separately through an approved internal channel.
- Supersedes the generic public r0004 operations framework. Do not infer internal facts from this public derivative.

## 1. Objective and scope

Provide a lightweight operations specialist capability in the existing execution environment, with an extension to the existing L1 Workspace Viewer. Avoid a new execution engine, watcher, independent ledger, database, reporting service or standalone web application unless an evidenced gap and separate approval require it.
Reuse existing issue tracking, planning, documentation, test records and reporting capabilities. An existing reporting provider should remain responsible for its supported daily/weekly aggregation, comments and review reporting. The new capability focuses on cross-source evidence, missing management information, schedule and quality risks, and actionable decisions.

Actual operational records and development of the capability may proceed independently. Missing staffing assignments, detailed milestones or actual test results are not prerequisites to design. Display missing information as UNKNOWN. An unverified automated collaboration path does not prevent a separately authorized manual pilot.

## 2. Applicable public architecture references

| Reference | Design implication |
|---|---|
| [L1Hub setup r0011](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0011_20261211_KST.md) | Existing Windows/Linux collaboration, watcher/orchestration/publisher separation, approved skill synchronization |
| [Issue Analyzer integration r0003](L1_ISSUE_ANALYZER_L1HUB_WINDOWS_VIEWER_INTEGRATION_HANDOFF_r0003_20261212_KST.md) | Existing Work/Evidence, receipt-bound result publication and viewer readback |
| [Job-list LLM MCP r0002](L1_JOBLIST_LLM_MCP_END_TO_END_IMPLEMENTATION_HANDOFF_r0002_20261130_KST.md) | Existing runner, worker, execution receipts and read bridge |
| [Viewer management r0002](L1_VIEWER_OPERATIONS_SKILL_MANAGEMENT_DETAILED_DESIGN_r0002_20261128_KST.md) | Existing viewer authorization, read adapter, freshness and evidence |
| [Viewer ownership transition r0002](L1_VIEWER_DEVELOPMENT_OWNERSHIP_TRANSITION_HANDOFF_r0002_20261130_KST.md) | Existing viewer development ownership and regression testing |
| [Project Control Center r0001](L1_PROJECT_CONTROL_CENTER_WORK_GPT_HANDOFF_r0001_20261128_KST.md) | Unified oversight without another execution engine |
| [Integrated architecture](CoWork_L1_Integrated_Architecture_20261125_KST.html) | Existing architecture boundary |
| [CoWork reuse contract](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/ops/CONTRACTS/SKILL_DISCOVERY_AND_REUSE_V1.md) | REUSE / CONNECT / evidenced EXTEND / DEFER |

These references describe contracts and design candidates, not evidence of current internal host installation. The public r0011 records host G0–G4 as NOT_RUN. Confirm actual installed versions and supported entry points before making changes.

## 3. Logical architecture

```mermaid
flowchart TD
    S[Approved source systems] --> C[Existing read adapters]
    L[Existing reporting provider] --> C
    C --> A[Linux operations capability]
    R[Approved manual or existing scheduled execution] --> A
    A --> D[Deterministic validation and comparison]
    D --> E[Optional evidence-linked LLM analysis / existing specialist skills]
    E --> W[Existing Workspace and evidence read contract]
    W --> V[Existing Viewer]
    V --> U[Authorized human decision]
    U --> S
    X[Windows design and review] --> H[Approved internal collaboration path]
    H --> A
```

The watcher validates and dispatches eligible requests, not specialist analysis or skill publication. Existing approved publisher performs permitted publication and remote verification. Existing execution system owns run/receipt state. Existing Viewer displays read-only decisions and evidence. Do not assume an internal connection from the public repositories or a direct host connection from a design assistant.

## 4. Reuse candidates

- Existing issue/document/planning adapters: REUSE or CONNECT after confirming permissions, pagination and actual API contracts.
- job-list, runner/worker, autotask-builder and skill-updater: REUSE approved execution, scheduling and installation responsibilities; do not create dual schedules or conflate installation with execution.
- l1-fix-workflow and work-ledger-kernel: CONNECT existing Work/Evidence, preserve lineage, no forced per-entity Work or duplicate ledger.
- issue-analyzer, code-analyzer, p4-code-owner, hld-composer and knowledge-updater: CONNECT existing specialist output or authorized calls; do not recreate the analysis engines.
- Existing approved publisher: REUSE receipt validation, remote verification and publication recovery.
- Existing Viewer: EXTEND candidate only for evidenced missing operations views.
- New specialist skill (working name l1-part-operation): candidate, not a confirmed installed component. Minimize implementation to gap-specific operations logic.

## 5. Functional design and state contracts

| Capability | Generic behavior |
|---|---|
| Feature tracker | Track phase ownership, targets, source status and evidence; distinguish development completion from validation and integration evidence and subsequent regression. |
| Validation checker | Compare design-plan revision, linked validation results, test environment, scope and evidence. Missing evidence is a separate risk, not an unauthorized rewrite of original status. |
| Schedule and risk | Compare approved targets with observed state, highlight missing owners/dates and evidence-based delays; do not infer unspecified targets. |
| Quality tracker | Link test runs and related defects, compare like-for-like build/scope, distinguish executed, pass, fail, blocked and unexecuted. |
| Action advisor | Prioritize evidence-linked actions requiring human attention. No autonomous assignment, issue writes or formal approval. |
| Goal tracker (optional) | Link authorized objectives and deliverables; restrict individual records; no automated performance evaluation. |
| Result connector | Existing latest state, change history, source references, execution and receipt evidence. |

Normalize stable source IDs, scope, observation time, revision, collection status, rule version and evidence links. Preserve source systems as authoritative. Unknown counts are not zero. Incomplete or failed collection must not imply resolution. Retain the last successful snapshot and expose errors and freshness. Deduplicate repeated observations, test runs and actions. Distinguish source status and evidence-based risk; use deterministic calculations for counts, dates, thresholds and comparisons, and bounded language model analysis only for explanations and proposed actions. Reject unsupported assertions. Do not invent schemas or APIs; confirm the existing read/write contract first.

## 6. Viewer and operating loop

P0: action-focused overview, feature/validation evidence, missing phase ownership and dates, source freshness and run status.
P1: milestone/quality trends, authorized goals and existing diagnostic results.
Reuse existing reporting views and links instead of rebuilding reporting or review management. Existing authorized access is enforced at the server/data layer, not just hidden menus.

Collect -> validate scope/completeness -> compare with previous valid snapshot -> apply approved deterministic rules -> propose actions with evidence -> show current state and history -> human review in source system -> collect again.

Use a manual authorized pilot before any scheduled execution. A schedule or a watcher must not be duplicated. A publication failure should retry publication of the existing valid result, not rerun the model or job. Execution uncertainty must fail closed.

## 7. Implementation gates (proposed)

| Gate | Exit evidence |
|---|---|
| G0 | Read-only discovery of existing sources, permissions, installed skills, actual runner, viewer and publication contracts; reuse/gap map. Reuse existing verified host observations. |
| G1 | Minimal design with mapping, rule and authorization boundaries, UI, failure recovery and test plan. Independent review through an approved path where required. |
| G2 | Read-only P0 pilot on synthetic and approved representative inputs. Evidence-based feature/validation and schedule exceptions. |
| G3 | Existing viewer integration in isolated test environment; drill-down, authorization, errors and regression tests. |
| G4 | Authorized scheduled execution, deduplication, recovery, receipts and actual viewer readback; automatic collaboration separately verified. |
| G5 | Optional expansion based on demonstrated benefit and access controls. |

All gates NOT_RUN. No personal data, internal business evidence or credentials may be published in a public repository.

## 8. Acceptance tests

1. Repeated source collection does not duplicate objects/actions.
2. Auth failure, missing pages and partial collection preserve last valid snapshot and surface errors.
3. Undefined classifications remain unknown or candidates.
4. Source completion with validation evidence missing remains source completion with a separate risk.
5. Completion with missing integration evidence shows mismatch, not automatic source edit.
6. Changed design plan, missing result and access denial are distinguishable.
7. Wrong build/scope or unexecuted tests do not satisfy quality acceptance.
8. Test results and actual defect records remain distinct; duplicate run detection and comparable conditions.
9. Existing reporting/review counts match approved definitions without duplicate reporting.
10. Unspecified milestones and incomplete assignments do not block unrelated functions.
11. Unsupported LLM assertions are rejected or unknown; deterministic results survive.
12. Unauthorized direct URL/API access and publication are blocked.
13. Viewer summary/detail/source links, freshness and existing functionality verified.
14. Overlap, failures and retries do not duplicate execution or publication.
15. Existing runner/worker/skill contracts and actual evidence/receipt lineage preserved.
16. Authorized manual pilot remains independent of unverified automatic collaboration.
17. Rule version and comparison scope are traceable.
18. Operational benefit measured against an existing baseline without introducing duplicate input.

## 9. Receiving assistant instruction

Use the approved internal handoff separately. Start by preparing one read-only G0 request for the actual internal execution host. Reuse verified existing observations, identify exact source/permission and active version evidence, and map REUSE/CONNECT/EXTEND/DEFER. Do not assume direct access. Do not block design on incomplete operating records. Produce G1 design and verification proposal after G0. No unauthorized system writes, deployment, scheduled job activation or independent review invocation.

This public design derivative is not the internal handoff and is not proof of implementation, delivery, execution or independent review.
