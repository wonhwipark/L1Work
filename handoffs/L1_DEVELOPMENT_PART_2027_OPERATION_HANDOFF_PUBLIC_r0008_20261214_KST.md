# Development Team Operations Agent — public architecture handoff r0008

- Revision: r0008, 2026-12-14 KST
- Status: R1 ACCEPT_WITH_CORRECTIONS on public r0007; M1–M7 and m1–m7 incorporated as design; B-0 open; G0–G5 NOT_RUN; r0008 independent review NOT_RUN.
- Public derivative only. This document intentionally omits personnel, organization-specific requirements, product identifiers, internal targets, evaluation information, internal system identifiers and internal work evidence. The authorized internal r0008 must be delivered separately through an approved internal channel.
- Supersedes public r0007; preserves source boundaries and non-duplication rules. Section 11 is normative wherever earlier proposals conflict. Do not infer internal facts from this public derivative.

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

P0: action-focused overview, feature/validation and integration evidence, missing phase ownership and dates, basic milestone and quality-target attainment, source freshness and run status.
P1: comparative quality trends, dependency forecasts, authorized goals and existing diagnostic results.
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

## 9. Prior receiving assistant instruction (superseded by §11.5)

Use the approved internal handoff separately. Start by preparing one read-only G0 request for the actual internal execution host. Reuse verified existing observations, identify exact source/permission and active version evidence, and map REUSE/CONNECT/EXTEND/DEFER. Do not assume direct access. Do not block design on incomplete operating records. Produce G1 design and verification proposal after the minimum independent-source G0 checks; continue synthetic-only work where real access is blocked. No unauthorized system writes, deployment, scheduled job activation or independent review invocation.

This public design derivative is not the internal handoff and is not proof of implementation, delivery, execution or independent review.

## 10. r0007 baseline — package investigation and earlier integration design (conflicts superseded by §11)

Observed on 2026-12-14 KST: the published `public-skills-20261212-updater-v0.5.45` GitHub Release contains 17 public skill ZIPs and no Viewer ZIP. The older public-skills-20261212 and public-skills-20261210 release lists likewise contain no Viewer. Do not confuse the skill updater release with the Viewer. The latest Viewer ZIP observed in L1Work main's complete tree is [l1-workspace-viewer-wiki-integrated_v0_5_8_1127.zip](../l1-workspace-viewer-wiki-integrated_v0_5_8_1127.zip), 301164 bytes, Git blob 16f424684acc29b83f53c1d64a696edec17b1105. Its VERSION is 0.5.8 and DEVELOPMENT_SOURCE_MAP_V058.md / README_INTEGRATED.md mark it a development candidate NOT FOR DEPLOYMENT; host API and E2E NOT_RUN, full existing regression NOT_RUN. The embedded source-pin.json still declares version 0.5.7 and an older baseline/change scope; treat this as provenance inconsistency, not evidence of active version. Reconcile package manifest, source-pin, exact bytes, release classification and active host before building any production candidate. Never overwrite or downgrade the active host with this public reference. Existing Viewer ownership remains with the approved host-side development workflow.

### 10.1 Actual package observations and minimum proposed changes

The ZIP directory and selected actual files were inspected statically; no browser/host tests were run. File names below are actual package paths beneath viewer-wiki-ui/; proposed names are explicitly marked.

| Observed baseline | Evidence and integration proposal |
|---|---|
| index.html | Existing view-nav has today-open, Work, Knowledge, recovery-open, source-map-open, Files; today-view and source-map-view separate sections. Add one Part Operation menu/button and one section under the existing shell, only if active baseline matches. Reuse responsive navigation, search/filter conventions, theme and panel behavior. |
| assets/app.js | route() recognizes Source Map, #/today, #/recovery and document routes; it handles route selection, context events and existing document navigation. Add a bounded route branch and lifecycle integration, with a dedicated render/cancel path and no default-route changes. Respect existing unsaved Write/edit guard and context lifecycle; no silent route changes during unsaved edits. |
| assets/source-map.js | Existing route/href/render/cancel, createGate latest-wins, normalizeResponse, explicit Knowledge resolution. Reuse the pattern, not Source Map data semantics. Proposed separate part-operation module and its own generation/cancel tokens; validate scope, state and stable entity references. |
| adapters/adapter.js | WikiAdapter is frozen, fixture/readOnly/SYNTHETIC_FIXTURE_ONLY. listRoots, getDocument, getDocumentMeta, getIssueSnapshot, source-map search/resolve are presentation contracts; not host APIs. Add only a scoped read adapter after G0 verifies existing server authority. Do not mutate the frozen object, infer a new endpoint or directly access business tools from the browser. Fixture adapter remains explicit synthetic. |
| assets/navigation.js / preferences.js / style.css | Reuse navigation behavior, focus, preference and style patterns; do not persist business records in preferences/localStorage. |
| assistant-client.js / assistant.js / write-client.js / write-ui.js | Existing assistant and Write remain separate. Do not reuse chat as run scheduler; no new write actions, no automatic model calls from viewing or refreshing. Existing Write/assistant bytes unchanged unless a separately evidenced integration defect requires approval. |
| tests/ and tools/build_release.py | Existing test and build entry points; add focused fixture tests, browser navigation and security tests; rerun full existing suites and compare generated artifact/hash. Old test result files are historical, not current PASS. |

G0 A/B/HOLD: A = verified existing authenticated read contract can provide allowed scoped projection, so change UI only; B = existing server auth verified but a mandatory field/lookup is missing, propose minimal extension to the same provider with approval; HOLD = active version, trust boundary or safe read contract unresolved, continue synthetic UI only. Never infer server routes from frontend ZIP. If active version differs, inspect only changed contracts and rebase design on active approval source. Prefer existing operations menu if present, otherwise one top-level entry; candidate hash route #/part-operation is a proposal, not an installed endpoint.

### 10.2 User-facing composition and state

One menu, default Action view; sections within it: Actions, Feature/Validation, Quality targets, Agent state. Secondary milestone trends and authorized goals only after MVP. Existing Today remains individual Work/assistant area; optional small link/count only when scoped and complete, no second task database. Existing Work detail and existing document routes are drill-down destinations, using authorized server-resolved opaque IDs; links to source systems follow current allowlist. A click on Refresh reads the latest stored result, never starts a collection, Job or LLM. No new user double-entry fields. Desktop list + detail and mobile stacked cards; filters by permitted scope, module, owner, status and period. Include per-source observed/fetched timestamps, last successful result, collection error, rule version, source evidence and human next action. A failed permission check clears previous data and outstanding requests; scope switch/logout/401/403 must clear cached responses, not retain confidential data. Same authorized scope transient error may show previous values marked stale only. No sensitive browser persistent storage or shared HTTP caching. Render source content as text; no executable markup or untrusted instructions. No public or external publication of actual results.

### 10.3 Producer/consumer and trigger contracts (logical, not fabricated API names)

| Producer | Invocation / input | Output and owner |
|---|---|---|
| existing source readers / reporting provider | approved scope, stable IDs, read cursor/time window; existing provider's actual report capability only | source status/revision/completeness/evidence; source system remains authority; no redundant reports |
| operations specialist | one approved manual or scheduled collection; scope + policy + source refs; compare last compatible snapshot | deterministic exception/quality assessment, delta and actions; existing Workspace writer/receipt path only; no standalone ledger |
| existing diagnostic skills | existing result lookup by linked Work/issue; fresh expensive analysis only under independent approved scope | existing specialist result and Work/Evidence, not copied into new knowledge/issue history |
| existing scheduler/runner | approved schedule or manual request; scope/rule version/idempotency key, common lock; one scheduler | Run ID/receipt/failure state owned by runner; no execution from browser |
| existing publisher | only if publication separately needed and authorized; existing result/receipt or approved skill manifest | same-result readback, not re-execution; existing publisher owns CAS and receipt |
| existing Viewer | authorized session + scoped query of last published/available result via server | read-only display, no operational writes or new scheduler |

No forced Work per issue, finding or periodic observation. Reuse existing run evidence and current Work relationships. Define mapping in G1 only after G0 reads actual interfaces. Unavailable source/provider does not stop other independent scopes; mark incomplete. LLM optional, low-resource bounded input; deterministic counts, comparisons, dates and verdicts survive model failures. Untrusted source content is data, not executable instruction.

### 10.4 Autonomous monitoring and priority changes

P0 includes basic quality/target attainment and milestone exceptions; exact organization-specific goals live only in authorized internal policy. No target/denominator/scope/build evidence means UNKNOWN; pass coverage and execution coverage separate; failures/unexecuted/blocked do not satisfy all-pass; elapsed time and crash evidence independently required for stability. No fabricated risk due date or owner. Trend comparisons require compatible scope and build; exclude reporting-provider functions already covered. Proposed one daily pre-work run plus one pre-weekly reporting checkpoint using one existing scheduler and configurable local times; coalesce overlap, do not schedule until separately approved and verified. Classify findings NEW, CHANGED, PERSISTING, RESOLVED_VERIFIED (only complete comparable evidence), UNKNOWN_STALE. Stable finding key = scope + source entity + rule ID; rule changes and partial coverage do not silently resolve. Surface new/worsened and overdue action first; suppress repeated unchanged alerts, retain visible persistent risks. No notifications until approved existing channel; no autonomous Jira edits, assignments, formal signoff or automatic performance scoring. A weekly report continues to be produced by the existing provider; offer only evidence-backed supplemental exceptions.

### 10.5 Minimal G0 and one-shot resume

Use previous same-scope fresh host observations from r0011 and relevant Viewer/Job-list work; do not repeat global setup. One Linux read-only request first: (1) existing permitted feature/planning/document/test/report source paths and one representative sanitized evidence mapping per available source; (2) actual active Viewer build/loader and existing read provider/auth/session/error/fixture contract; (3) existing runner/scheduler and writer/Evidence readback mapping, only gaps for this capability; (4) role/permission and policy definitions. Windows only if actual design/approval path requires missing Windows evidence. No install, write, new Job/model execution or review in G0. Return one compact table: item | scope | observation time | active version/entry point | exact permitted evidence | interface inputs/outputs | REUSE/CONNECT/EXTEND-candidate/DEFER | gap | next owner. Distinguish access denied and verified absence. G0 can close with independent gaps marked BLOCKED and a minimal proven pilot scope; actual source unavailable does not justify inventing data. G1 returns one minimum change map, rollback/compatibility, test evidence and explicit approval boundary. Manual pilot first; actual scheduled operation and auto-CoWork tested separately.

First receiving assistant output: stage | next paste location | one Linux read-only block | response format | next action. User copies one block and returns one result. Resume block: same Work/REV or unissued | scope | last checked time | verified sources/active versions | G0/G1 status | evidence refs | remaining blocker | next paste location and exact next request. Existing r0011 common-lock/receipt recovery and manual fallback remain authoritative; no second governance loop.

### 10.6 Added acceptance and benefit criteria

Extend tests 1–18 with: route/open/back/direct URL/unsaved guard and keyboard focus; source scope and stale response race after logout/switch; fixture status explicit, no actual host inference; Refresh has zero new execution and zero new model calls; signed-in authorized detail vs unauthorized direct URL/server response; build/package provenance mismatch blocks production; source-map, Work, Knowledge, Today, Recovery, Files, preferences, assistant and Write regression; build/manifest/rollback and real active readback separate. Test daily/weekly overlaps, duplicate findings, rule revision, partial scope, verified resolution, explicit old snapshot, target attainment and unknown denominator. Use a baseline and matched pilot scenario with actual human minutes (daily source checking, weekly preparation, follow-up), clicks, copy/paste, duplicate inputs, confirmed missed risks, false positives and action acceptance. Proposed success: net human effort lower than baseline without loss of critical evidence/permissions and no additional duplicate input; quantify before deciding threshold and wider rollout. Record baseline and pilot values, scope, observation period and exceptions; no invented savings or automatic approval. Record synthetic tests, static review, candidate, actual host test, deployment and operational result separately.

### 10.7 Historical R1 review scope (completed with limitations; see §11.1)

Request one formal static independent review of this PUBLIC sanitized r0007, actual public Viewer reference, canonical architecture and supporting published design contracts. Ask reviewer to examine exact files, compatibility, UI and data ownership, P0 target/monitoring logic, G0 minimality, user effort, security, release/active mismatch and failure modes. Reviewer must give severity, evidence/file/section, counterexample, proposed correction and verification, distinguish design and host NOT_RUN, and report what sources were actually read. Review is not deployment or host validation. Internal full requirements and personal/business data are excluded; internal-only validation of their mapping remains separate. Do not invoke any host code, change watcher/policy or bypass protected signer. 


## 11. r0008 normative corrections following independent R1

This section overrides conflicting earlier design proposals; the earlier public investigation is retained for provenance. Internal operational requirements and actual records remain outside the public review scope.

### 11.1 Disposition and evidence

Claude and GPT disposition: ACCEPT_WITH_CORRECTIONS on the public r0007 design text. Zero blocking design defects, seven MAJOR and seven MINOR findings. [Review result](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/reviews/REQ-L1-PART-OPERATION-VIEWER-DESIGN-R1-20261214/REVIEW_RESULT_1.md) and [receipt](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/receipts/REQ-L1-PART-OPERATION-VIEWER-DESIGN-R1-20261214/RECEIPT_1.md). RID REQ-L1-PART-OPERATION-VIEWER-DESIGN-R1-20261214 rev 1, Work L1-PART-OPERATION-20261214-001, package SHA-256 db7d9677e9a557e27d401f58b50d751a88a231d85a7f09481972d473edc4836c. REQUEST/PIN/READY/approval payload/dispatch/result/receipt identity and digest bindings match; receipt ok=true, watcher 0.2.36, execution COMPLETED. Independent cryptographic signature verification NOT_RUN. Reported cost $0.26 from user notification, not a receipt field.

B-0 OPEN: reviewer could not read nested Viewer ZIP and did not inspect any of its files; r0011 was not read, Viewer r0002 was only scanned for headings/keywords. The design review is complete but actual source compatibility and ZIP provenance are NOT independently verified. AR01–10 were mapped from review scope topics, not labels present in the HTML. GPT's previous static package inspection is not independent confirmation. r0008 incorporates all 14 design findings, not an implementation pass. No additional review, host execution, code change or deployment authorized or performed in this revision.

### 11.2 M1–M3: durable run evidence, finding identity and one execution path

M1. Default G1 design: one logical Evidence artifact per authorized integrated run, written through the existing Workspace writer with actual run owner/reference, revision and receipt. Do not create a Work for each finding. Confirm physical location and actual write/read contract in G0a. Artifact contains scope_id, canonical source_window, source revision/completeness and observed/fetched times, rules and policy revisions, fingerprints, denominator evidence, deterministic snapshot/findings/notification transitions, previous compatible artifact ref and Run/Receipt. Commit/CAS and readback using existing writer; latest successful selection is derived by existing read/index contract, not an independent ledger or hidden state file. Partial/denied/failed runs preserve diagnostic status without replacing the last complete baseline for affected scope. Local cache is disposable. Reconstruct identical lifecycle from stored artifact alone after deleting cache. If existing writer cannot support this, HOLD or separately approved minimum extension; no invented API or database. Publication retry republishes same valid artifact, never reruns an uncertain job.

M2. Stable finding identity = (scope_id, entity_id, rule_id, discriminator). Discriminator distinguishes stable TC/scenario/field entities with explicit sentinel for singleton. rule_version and build/scope fingerprint/denominator revision are attributes, never part of the identity. Stable scope rename does not change ID. Changed version/fingerprint => UNKNOWN_RULE_CHANGED or UNKNOWN_SCOPE_CHANGED, no inferred closure. Maintain migration mapping old/new rule IDs/versions, same/split/merge/retired, discriminator mapping and comparability/approval evidence. SUPERSEDED only with explicit migration evidence, not resolved. RESOLVED_VERIFIED needs complete, comparable evidence that the cause is actually removed, not omission, filter, scope change or loss of permission.

M3. Separate collection status (COMPLETE, UNKNOWN, STALE, PARTIAL, DENIED, ERROR) from finding lifecycle (NEW, CHANGED, PERSISTING, RESOLVED_VERIFIED, UNKNOWN_RULE_CHANGED, UNKNOWN_SCOPE_CHANGED, SUPERSEDED) and notification status (ELIGIBLE/SUPPRESSED). UNKNOWN no evidence; STALE previously verified data within current authority; SUPPRESSED only repeated alert, finding remains visible. Execution idempotency key = scope_id + rule_version + canonical source_window, not daily/weekly purpose. Use existing runner lock. Weekly checkpoint reuses compatible complete daily artifact inside pre-approved configurable freshness; joins active run without new execution; if no valid result, existing runner may retry only verified terminal failure with same logical key and distinct attempt ID. Uncertain execution HOLD. No duplicate schedule; G0a names exactly one existing scheduler (approved Job-list path or actual approved OS scheduling path); do not attach to unrelated skill-updater cron. If unverified, manual only. New/worsened/overdue alerts only through authorized existing channel, suppress unchanged repeats.

### 11.3 M4–M6: server read-only guarantee and shared Operations area

M4. Viewer route reads stored authorized projection only. Server read handler has no call path to collection, enqueue, LLM, operational write or on-demand recompute, including cold start. NO_RESULT if no artifact, ERROR on store failure, stored snapshot on success. Runner/approved manual path alone executes. Test backend runner/model/write counters = 0 for Refresh in empty, failed and valid store.

M5/m6. All protected HTTP responses Cache-Control: no-store; no persistent browser or service-worker cache. Request/response token binds principal_id + authorized_scope_id + auth_epoch + request_generation; invalidate epoch, cancel in-flight and clear DOM/state on login/logout/scope/principal change. Every returned response must match all components and current authorization; recheck per-object authorization on every server request, opaque IDs are not access control. Reverify auth before protected view restoration on hash navigation, back/forward, BFCache or tab restore. Preserve existing unsaved-edit protection except authorization revocation takes precedence.

| Condition | Clear/retain rule |
|---|---|
| 401/403, auth check fails or unknown, logout, principal/scope change | Clear protected data and pending requests; if denied scope ambiguous clear all; no previous display |
| Network error or 5xx with same authorized principal/scope and independently verified valid session | Last valid in-memory data may be marked STALE with observation time and error; if auth cannot be verified clear |
| NO_RESULT, other 4xx, schema mismatch | Distinct states; no previous normal display; zero only with verified completeness |
| Success | Accept only current auth epoch/generation/scope and validated schema |

M6. G1 default: one shared Operations parent, reusing existing menu if present; Skill Management and Part Operation are separate authorization/data scopes inside it. Reuse common read provider/auth/clear/lifecycle helper or minimum extension within existing authority. No second top-level operations menu or independent authentication mechanism. Confirm actual active Skill Management availability; no implicit deployment. Preserve Today, Work, Knowledge, Recovery, Source Map, Files, preferences, assistant and Write. Previous v0.5.8 createGate pattern alone does not prove principal isolation. Use actual active baseline in G1 change map. UI drill-down uses existing authorized links and per-object server checks.

### 11.4 M7: quality denominator and target integrity

Each snapshot records approved target ID, total denominator and test-set IDs or digest, source revision, exclusions and approval evidence; pass/fail/blocked/not-run/N/A separately. N/A is not unexecuted and may not be silently excluded. Change in denominator or scope => DENOMINATOR_CHANGED, block improvement/attainment until authorized acknowledgement in source system and a new baseline. Acknowledged reduced scope does not automatically satisfy an unchanged all-target-tests-pass policy; require official target change evidence separately. Same pass count and smaller denominator must not be reported as improvement. Duration and crash evidence independently required for stability; missing denominator/build/scope => UNKNOWN. P0 basic quality and target status maintained, detailed trends P1.

### 11.5 m1/m2/m4/m5/m6 — bounded one-shot handoff

Work GPT is text-only for this workflow and cannot directly reach Linux; user relays one block. Windows Claude Code uses the existing Core file exchange when needed; no claim of actual automatic host connectivity. Reuse fresh same-scope earlier observations. First G0a, then G0b only if needed. Each source max 5 rows, 180 characters per row, max 40 rows total; extra details remain in authorized environment, references only. No raw records, credentials, logs, real issue identifiers, personal or restricted data in outward response. Field names/types, availability, anonymized counts and approved opaque evidence references only. Distinguish NO_RESULT/DENIED/UNKNOWN/VERIFIED_ABSENT. No writes, installation, job or new model calls.

Copyable first assistant prompt:
```text
Use authorized internal r0008 and section 11 corrections. No renewed setup interview. Output only the G0a read-only block below first; reuse existing valid evidence and request G0b once only if needed. After evidence, produce REUSE/CONNECT/EXTEND-candidate/DEFER and A/B/HOLD; minimum G1 design, tests, rollback and next action. B-0 open; no new review or deployment without approval.
```
G0a:
```text
Read only. Confirm only missing existing evidence for (1) active Viewer build/load, existing Operations/Skill Management/menu/route and read/auth/clear contracts, (2) runner, one approved scheduler candidate, lock/receipt, (3) one Evidence artifact per run through existing writer and readback/reconstruction, (4) authorization/error/freshness contracts. Never infer host from public ZIP. No writes/install/job/new model calls. Return at most 5 rows/source, 180 characters/row, 40 rows total; no raw or restricted data. Row: item | scope alias | time | active version/entry point | permitted field/type/availability | opaque evidence ref | reuse decision | gap/owner. NO_RESULT/DENIED/UNKNOWN/VERIFIED_ABSENT with reason. End A/B/HOLD and one next action.
```
G0b only if needed:
```text
Read only. Confirm minimum approved representative source mapping for feature design/validation evidence missing and wrong build/scope. Confirm only missing P0 test denominator/revision/target/run/quality and existing reporting capability fields. Reuse G0a evidence. Same response bounds, no raw data, no writes/install/job/model calls. Unknown/blocked separate; end one next action.
```
Resume: Work/REV | scope | observation time | verified source/active version | G0a/b/G1 | evidence refs | blocker | next paste location and exact next request.

m2. Each proposed LLM action must cite existing permitted evidence IDs from deterministic input and match entity/scope and allowlisted enums. Drop unsupported, contradictory or unauthorized claims. Proposed caps: 20 exceptions, 4000 input tokens or lower verified model limit, 60 seconds per invocation; freeze at G1. Beyond cap/error use deterministic-only fallback with coverage disclosed; no automatic extra calls. m6 object authorization in §11.3. m7 in §11.7.

### 11.6 m3: minimum pilot and benefit prior commitment

G2a smallest pilot: one existing authorized source/read path where sufficient; two rules (validation evidence missing and wrong build/scope), an Actions report through existing Work/Evidence display; no new Viewer menu for pilot. Unsupported rule => UNKNOWN, no fabricated source. Add only minimum approved connections. G2b expand remaining P0 after benefit/permission/mapping validated. Proposal to freeze before pilot with owner approval: five matched daily observations and one weekly checkpoint; ≥20% reduction in total human management time compared with same-scope baseline, zero critical misses on seeded known cases and blind source comparison, zero added duplicate input, no loss of permission or existing critical evidence/functionality. Small sample, not broad statistical claim. Track false positives, accepted actions, clicks, time using automatic timestamps or brief logging. No retroactive threshold adjustment. If not met, improve/stop; defer new UI until benefit supported. Actual savings UNKNOWN.

| Gate | Exit condition (all NOT_RUN) |
|---|---|
| G0a/b | Minimum verified host/source evidence, existing writer/runner/auth; A/B/HOLD; isolate blocked scope |
| G1 | Real contracts for M1–M7, migration, ownership, shared Operations, single scheduler, tests and rollback; freeze pilot scope/sample/threshold |
| G2a/b | Manual existing Evidence Actions pilot, then minimal P0 expansion after benefit/authorization; synthetic vs actual evidence separate |
| G3 | B-0 independent source confirmation and provenance reconciliation, actual active build compatibility, shared UI/security and full regression, rollback; deployment separately approved |
| G4 | One approved scheduled execution, receipts, dedup/recovery and actual Viewer readback; automated collaboration separately verified |
| G5 | P1 optional expansion after evidence of benefit/permission |

### 11.7 B-0 / m7: source readability and named G3 entry gate

Before G3, independently confirm actual relevant Viewer files. Supply readable extracted text and listing bound to exact original ZIP SHA-256 5d7935edba33bf062d167c95f3a44c620c683c33accc9c7aadacb69561fa73de, entry names, byte counts and entry SHA-256, not another unreadable nested ZIP alone. Include VERSION, README, DEVELOPMENT_SOURCE_MAP, source-pin, index, app, adapter, source-map, navigation and related Write/assistant/tests/build source. Require reviewer to identify files/functions actually read and compare necessary r0011/r0002 sections; explicitly define AR mapping in scope. Close B-0 only by approved independent source evidence, not author's static check. Reconcile original ZIP SHA/manifest/VERSION/source-pin and active build lineage before candidate integration; public v0.5.8 source-pin declares 0.5.7, do not deploy until reconciled. G0/G1/G2 existing Evidence or synthetic path can proceed independently; G3 HOLD until resolved. Additional independent review request needs separate approval; not submitted by this revision.

### 11.8 Added verification matrix (design only)

| Test | Required result | Finding |
|---|---|---|
| AT-25 | Delete cache/restart, reproduce NEW/PERSISTING from Evidence; partial does not overwrite good baseline | M1 |
| AT-26 | Two same-rule findings, changed build, stable scope rename, rule split/merge: no collision or false closure | M2 |
| AT-27 | Fresh daily+weekly one artifact; join in-flight; terminal failure retry, uncertainty HOLD; distinct unknown/stale/suppression | M3 |
| AT-28 | Server and browser refresh in empty/failed/valid store: runner/model/write=0 | M4 |
| AT-29 | Delayed A response after B switch and logout; back/BFCache/direct URL, status table/no-store/per-object auth | M5/m6 |
| AT-30 | One shared Operations menu/auth-clear helper, separate scopes, all existing feature regression | M6 |
| AT-31 | Same pass count/reduced denominator, N/A vs not run, target source acknowledgement | M7 |
| AT-32 | Bounded G0 no raw data; no-result rows; one scheduler; text relay/resume | m1/m4/m5 |
| AT-33 | Invalid evidence IDs or cap/error => deterministic-only, no unsupported action | m2 |
| AT-34 | Precommitted matched pilot/ground truth/effort and no new menu before benefit | m3 |
| AT-35 | ZIP/manifest/source-pin mismatch or unverified active baseline => G3 HOLD; independent extracted text review | B-0/m7 |

These tests have not run. Common architecture/CoWork policies and actual Viewer files are unchanged. Potential common process improvements (readable source review packets, explicit AR topic labels, common Operations menu, denominator and identity rules) are proposed, not global changes. NEXT_ONE_ACTION: use authorized internal r0008 for minimal G0a; B-0 confirmation before G3. Independent review of corrected r0008 is NOT_RUN.
