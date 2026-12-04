---
atom_family: TKT
atom_id: AN-T-4190
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Serve admitted read-only queries through the Rust DB Kernel

## Work

- Move capture, transformations, writes, publication and generation decisions to the admitted Python owners.
- Retain Project isolation, atomic publication, error receipts and query behavior. C115 opens completed generations read-only and runs admitted queries.
- Profile the full path, including Python generation, query streaming and the technical query log.

## Staged C115 boundary

The owner can create an empty DuckDB at a supplied path without overwriting an
existing path, or open an existing database read-only. One C115 process serves
multiple selected databases concurrently. Verify separate database credentials,
technical-log and query state, and reject cross-database access and public SQL
writes. Creation does not transfer Project publication authority to C115.

AN-T-4190 qualifies C115 as an isolated read-only query Kernel and then qualifies the selected route with Python-owned generation publication. Current is the default. C115 has zero cross-Component code imports and exports and zero outbound Component calls.

Admit the exact Project, caller and named operation on each selected route. The Python owner performs startup, Atom and rebuild work; C45 retains the admitted Workbench and save scopes. C111 has only its approved lifecycle catalog RO operations. C21 and C46 have no DB adapter grants. Existing typed routes remain until their replacements are verified.

Standalone controls may use the separate C45-only singleton grants RO `atom_audit_basis` and RW `atom_audit_publication`. Normal selected startup issues neither grant.

Native Current and selected mode use only `content.summary` on this basis. Generalized declared Content and background Atom audit remain open within the AN-S-2565 and CA-D-715 Spec scope. Standalone controls do not qualify those production paths.

Selected C115 is eligible only for observed Header schema mode 2. Use Current's effective Runtime Workbench setting, including its mode-2 default, and pin that setting at admission. Refuse explicit mode 1 before selected startup.

C59 owns Current watcher history, its SQL mirror and the reviewed Current empty live-run and Runtime diagnostic snapshots.

For selected C115, one live C45 Project Backend owns history through C15's non-Runtime watcher-history library. It owns continuation and relays scoped observations to the admitted Python owner. C115 has no watcher file access or publication responsibility.

The populated observations described by AN-S-2565 still lack production producers on this Current basis; populated setter controls are fixture evidence.

This later authority does not change AN-T-4200's C45 → Current C59 path or its historical release evidence. AN-T-4191 remains independent. AN-T-4190 retains its full parity and exact C63 acceptance requirements.

The Operator established the inbound boundary in @thread:thr_hxi6ijrbbr#msg=3921 and confirmed that DB adapters are libraries, not runtimes, in @thread:thr_hxi6ijrbbr#msg=3943. AN0's Stage 2 closure decision and approved grant scope are recorded at @thread:thr_ubfg8ww4bq#msg=162013.

## Immediate delivery scope

Qualify C115 create, open and query on the ordinary selected route, with an
explicit error on failure. Defer Current streaming, Arrow conversion,
producer read-ahead and their parity or memory optimization controls. The
Current mode remains the default; do not claim its streaming is complete.
Do not introduce retained query output or a Page fallback.

Query history and saved SQL definition durability are separate open work.
The history mechanism must be database-owned and must not delay a Run. A
separately authorized saved definition requires durable acknowledgement.
Neither mechanism stores output rows. Preserve earlier receipts and failures.

## Operator scope update: query output and technical logs

Run evaluates SQL once and returns output in one bounded stream. Do not retain
output for a later Page, Result join, refresh remap, Workspace reference or
file export. Workspace and clients must not depend on stored output. Preserve
in-flight generation leases until the stream settles and retire old generations
after their actual readers settle. A stream failure is explicit; do not replay.

C115 may write technical diagnostics. Database-owned lazy query history and
durable saved SQL definitions remain separate decisions, with no output rows.
Preserve saved-definition authority; history expiry must not delete saved SQL.
Project generations remain read-only to C115. No general public SQL write or
Project publication capability follows.

This update supersedes retained Result, Page, dependent-Result and output-remap
requirements in the historical migration inventory below. Preserve the old
receipts as evidence of their exact scope. Reconcile related Drafts and public
wire contracts before deleting the replaced implementation. The metadata path
values investigated in the private controls are not a release blocker.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Record exact Spec pins and resolve contradictions before implementation acceptance.

Use the revised query-only C115 boundary and the admitted Python ownership
declarations. Preserve the existing C112 routes and grants until their
replacements are verified. Current is the default.

For explicit C115 selection, check the declared edges and exercise the
actual allowed and denied routes. Check Project, Runtime, caller, interface
and operation scope. Verify C45's named routes, C111's catalog and exact
Atom reads, and denial of frontend DB access.

Record the scope of isolated bounded replay separately from explicit failure
results, full-size parity, Workbench SQL parity, full-path profiling and
AN2 acceptance with the exact C63 receipt. Bind each result or open item
to the candidate and route.

## Definition of Done

- Compare the Python and Rust servers on the same frozen Projects and SQL operations. Check startup, concurrent reads, incremental refresh and the existing Workbench SQL endpoints.
- On the exercised Current and selected C115 routes, record one explicit
  error for each failed invocation. Verify that it ends without automatic
  retry or fallback, including a switch from selected C115 to Current.
  Preserve the existing transaction and publication safeguards.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

Compare the fixed native `content.summary` projection on Current
`34ff806b` and selected C115 mode 2, including Summary extraction,
the rejection of a non-Summary SQL column, and one explicit error per
failed invocation on a real observed Header shape change. Verify that each
failed invocation ends without automatic retry or fallback.

Exercise the native audit reset targets and undeclared Relation findings. Native
selection does not issue async audit credentials. The general declared
Content seam and its audit operations have explicit fixture evidence
only. Full AN-S-2565 conformance requires a separate baseline with the
compiled declared schema on its native route.


## Query-only migration plan

The inventory and crosswalk below record the earlier migration plan. Apply the
Operator scope update above wherever they require retained query output.

This plan changes the target. Python owns capture, transformation, writes,
publication and generation activation. C115 opens completed immutable
generations read-only and runs admitted queries. Query-local state is allowed
only for Check, Run and Page. It cannot mutate a Project projection or decide
publication. The existing Rust publication path is not a fallback.

The old typed route and its scoped grants remain a migration inventory until
the replacement is verified. They are not the target contract. Preserve the
old receipts and tests; do not promote the expanded allowance or activate a
new grant. Current remains the default through the cutover.

### Responsibility and code crosswalk

Paths below are relative to `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC`.
A proposed owner is not a new cross-Component import grant.

| Responsibility | Existing code and target action |
| --- | --- |
| Capture, intake and scope | Keep C30 `FEATURE_TOOLS/ADAPTERS_C30/sources/capture` and C45 `workbench_queries/execution/source_dispatch.py`. Python validates captures and owns producer settlement. Delete C115 `atom_capture/` and capture-frame decoding after equivalent controls pass. |
| Atom, Header and Content projection | Restore or move the admitted Python C59 `kernel_services/native_projection/`, `kernel_graph/projection_rows/` and `kernel_model/schema_state/` logic to the Python transformer owner. Delete the corresponding C115 `atom_capture/*.rs` and `*.sql`. Keep mode-2 shape, rejection and the named `34ff806b` Summary comparison. |
| Realization Graph and imports | Reuse C61 realization capture and C59 `kernel_services/native_projection/import_tables.py`, `import_cache.py` and `kernel_graph/graph_store.py`. Python owns Graph, `stg`, `int`, `biz` and `mrt` work. Delete C115 `realization_capture.rs`, `typed_publication/graph_chunks.rs` and their transform SQL. |
| Startup, Atom and rebuild | C45 keeps public routing, admitted source/basis checks and stop ownership. The Python transformer owns startup and each rebuild decision. Remove C115 `publication.rs`, `typed_publication.rs`, `typed_publication/rebuild.rs`, `storage.rs`, `atom_basis.rs`, their target-specific routes and the expanded profile. Do not rename them as generic transaction or publication endpoints. |
| Audit and observations | Reuse Python C59 `kernel_model/audit_ingest/`, `kernel_graph/query_audit/` and C15 watcher-history ownership. Move only functionality not already present. Remove C115 `typed_publication/audit.rs`, `facts.rs` and `rebuild_audit.sql` after reset, undeclared-Relation, observation and dependent-Result controls pass. Preserve the distinction between native and declared-Content fixture scope. |
| Catalog and lifecycle | C59/Python owns publication of catalog and lifecycle lookup data; C111 keeps its admitted catalog and exact-path read capability. Remove C115 catalog construction and `typed_publication/lifecycle.rs`; retain only query execution required by the admitted read. |
| Result and Workspace | C59 `kernel_query/query_results.py`, `_result_lifecycle.py`, `query_database/result_sessions.py` and `workspace_storage/` are the existing Python owners to evaluate. Move Result refresh, dependency selection, identity remap, Workspace, saved state and publication decisions out of C115 `results.rs`, `workspace.rs` and `saved.rs`. Keep only query-local Check/Run/Page execution state needed to serve a query. |
| Query execution | Keep C115 read-only statement admission, typed result decoding and bounded delivery from `database.rs`, `database/retained_stream.rs`, `output.rs`, `values.rs`, `delivery.rs`, `grid.rs` and `toon.rs` only where needed for Check/Run/Page. Remove any write, projection, registry or Workspace responsibilities from those files. |
| Admission and transport | Preserve exact caller, Runtime, Project, endpoint and operation checks in `admission.rs`, `main.rs` and C112. Replace old C115 typed routes and write grants only after the admitted Python owner and query-only C115 route are verified. C111 remains read-only; C21/C46 receive no DB grant. Preserve unrelated C69/C91 and Current compatibility exports. |
| Tests and fixtures | Retain old receipts as history. Transfer each relevant control to the Python owner and real query route. Delete obsolete Rust publication fixtures, credentials, route tests and code only after the replacement proves their obligations. |

### Generation handoff

The existing Python C59 `QueryStore` owns a writable DuckDB connection. The
existing C115 process opens a separate writable database and owns the Result
registry. A separate Python writer cannot share that active writable file.
Do not add a C115 write or transaction endpoint, generic write grant or
competing writer to bridge that gap.

The Python owner builds a new private generation. It commits and closes the
writer, verifies its immutable identity and complete checkpoint, and only then
admits a C115 read-only handle. A single owner-controlled activation record
binds Project, Runtime, Manifest, Model, Structure, generation and the Result
and Workspace state. Atomically activate only a fully verified successor.

An in-flight reader stays on its pinned old generation. A retained Result or
Page remains valid for its declared lifetime and pins the state it needs.
Refresh affected Results against staged data in the Python owner before
activation. Install the complete remap with the generation; a partial remap
or failed refresh leaves the old generation and Workspace available.

Keep old files, query processes and scratch until their exact owners settle
and all reader and Result pins are released. Validate inode, generation,
Project and owner before cleanup. A signal, socket close or missing response
is not settlement. Unknown publication or activation remains unknown and
cannot authorize replay. A later invocation is explicit and independent.

### Clause-level Draft crosswalk

| Prior AN-S-5260/5261 obligation | Target owner and verification |
| --- | --- |
| Header mode 2, Current Summary and unsupported Header shape | Python C59 projection and Header schema own the checks. Compare the named `34ff806b` Current baseline with native C115 query output and exercise a real shape-change refusal. Mode 1 stays on its existing supported path until separately qualified. |
| Audit reset targets and undeclared Relations | Python C59 audit and relation owners compute and publish them before activation. Preserve actual target resets, untouched scopes and dependent Result checks. Declared-Content fixture evidence does not prove general conformance. |
| Observation roles and covered-empty scope | C15 watcher history and the Python owner retain order, scope and coverage. Verify real incremental refresh, loss and later independently admitted work; do not promote an unknown receipt. |
| Caller, Runtime, Project, operation and credential checks | C45/C111 retain their exact admitted access through C112. C115 admits read-only queries only. C21/C46 remain mediated. Update structured AN-S-5259, AN-S-5251 and AN-S-3059 declarations with the implementation; the retained typed declarations are not target grants. |
| Result lifetime, Page, refresh and Workspace remap | Python owner decides refresh, pins and remaps; C115 retains only query-local serving state. Verify old and new IDs, Pages, order, metadata, TTL, staged dependencies and atomic failure. |
| Current default, legacy callers and compatibility | Keep Current selection and C59/C67/C69/C91 exports until their actual consumers are migrated. Do not use Current as a fallback after a Selected failure. |
| Resource and cleanup controls | Python owner accounts for simultaneous old and new generations and retained Results. C115 has no publication spool. Bind the actual deployment cap and disk-backed owner scope; host samples do not prove custody or a resource reservation. |

The clause references below identify the pre-migration Drafts at source
`8a82b605`. They are the review baseline. A proposed owner or test below is
not evidence that its replacement is implemented or authorized. The old wire
and its controls remain in force until the verified cutover.

| Prior clause | Required behavior in the split and disposition |
| --- | --- |
| 5260:24–41, 78–88, 107–115; 5261:26–40, 58–67 | Keep caller, exact Runtime, Project, endpoint, interface and named-operation checks in the revised 5260 Guarantee and the admission row above. C111 retains catalog and exact-path read only; C21/C46 remain mediated. C112 has no independent authority. C115 receives only read authority; existing write handles remain only for their currently admitted owner until cutover. Pin Model, Structure and Status domains. Exact replacement grants and enforcement are open. |
| 5260:43–54; 5261:103–106, 126–127, 140–148 | Keep the existing public envelope, error and no-replay behavior. The Python owner must fence ordered query-log work before activation when that work is mirrored. A fence is not a commit receipt. Preserve the pending newer-Atom audit rule. Unknown outcomes remain unknown. The owner-side fence and delivery mapping require proof. |
| 5260:56–76; 5261:53–56, 69–79, 112–133 | Retire the C115 upload profile, framing and RW endpoint only at cutover. Preserve validation, ordering, bounded resources, explicit refusal and actual staging release in the Python owner. Preserve Graph-disabled, Graph-only, Result-only and Current alias semantics. Qualify new generation, Result and scratch capacity separately; the old upload numbers do not establish it. |
| 5260:90–105, 146–158; 5261:81–85, 108–110 | Python validates raw Model/module and Structure pins, publishes catalog, lifecycle and initial Atom together before readiness, and checks source scope and epochs on later work. Preserve rejection reason and scope, old generation, Results and Workspace on failure. Prove basis validation and atomic activation on the actual owner path. |
| 5260:117–130; 5261:92–106 | Preserve the exact Workbench operation and separate save authorization in the revised 5260 Guarantee. Preserve Boolean save classification, malformed-envelope denial and the documented 403/503 and result/error envelopes at C45's existing boundary. Do not transfer a write credential to C115. |
| 5260:132–144, 156–158; 5261:42–51, 129–138 | Preserve one SQL evaluation, bounded Run output, stable ordered Pages, metadata, TTL, pins and Result identity. Python owns refresh and Workspace decisions; staged dependent Results must be visible in order, with generation and complete remaps activated atomically. The secured query boundary and safe no-copy refresh remain proof obligations. Preserve Project/Result routing affinity until an equivalent pinning contract is verified. |
| 5260:160–168, 178–182; 5261:135–138 | Preserve denial of native generic read/write routes and unsupported carrier/containment shapes. Python derives mode-2 Header shape and publishes Atom/carrier roles together. Keep mode 1 on its existing supported Current path; do not activate selected mode 1 without qualification. Compare the named `34ff806b` Summary and test a real Header change. The retained in-process baseline is not a live Current route receipt. |
| 5260:169–177; 5261:140–143 | C45/C15 and Current C59 retain their respective history ownership; C115 has no watcher file access. Preserve ordered timestamps, retention, explicit covered-empty snapshots and target-specific observation exclusions. Verify real watcher delivery, loss and independent recovery at the owner. |
| 5260:184–195; 5261:145–148 | Python audit preserves undeclared-Relation findings, intake separation, Atom schema issues, scoped resets, audit ordering and dependent Results. Keep native denial of async audit credentials and caller-supplied Content/audit facts. The separately declared-Content fixture is not general conformance evidence. Exact owner access and route proof remain open. |
| 5261:150–162 | Preserve the C69, C91, C59 and C67 compatibility exports and their actual callers during migration. Remove only bindings shown obsolete after replacement; no new credential or generic factory follows. Re-run formal and access checks on the exact successor. |

The old C115 storage and exact part protocol are migration controls, not a
new Python wire contract. Each is removed only after its replacement has the
applicable validation, cleanup and error evidence. No authorized-transaction
execution capability is added to C115.

### Reconciliation with the AN-T-4215 query-only proposal

The AN-T-4215 proposal pinned by ledger `36851301` agrees that C45 and
Python producers own capture, projection orchestration, readiness, Results
and Workspace. Its inventory is based on `fed69214`; compare each operation
against the actual 4190 candidate before deleting a route or grant.

Its `database_write` API permits C115 to execute an admitted ordered SQL
batch, commit it and store application data. That conflicts with the later
4190 direction: Python performs all writes and activates a completed immutable
generation; C115 opens that generation read-only. The C115 batch API and its
write grant are not admitted by this Task. The proposal's successful Lean
examples prove its model, not permission for that write boundary.

The minimum split for this Task is: Python owns source admission, generation
building, all projection writes, atomic activation, Result and Workspace
lifecycle and cleanup. C115 owns read-only SQL execution and only the
query-local state needed for Check, Run and Page. C45/C116 preserve the public
interface and exact caller and operation checks. C111 retains its catalog and
exact-path read scope. No old operation or control is deleted before its
replacement is verified.

Prior C115-owned publication, rebuild, full-size and profiling receipts remain
historical evidence; they do not prove Python publication or the new handoff.
Re-run the same-frozen-Project Current and Selected route, Header refusal,
refresh and audit/observation controls, Result/Page remap and overlap, full-size
and resource profiling, exact matched Static and authority, and C63 on the
completed successor. Preserve each prior error and unknown outcome. The
34ff806b in-process Summary calculation is a partial baseline, not the named
live Current route proof.

### Loader and Transformer ownership reconciliation

The AN-T-4215 Loader/Transformer proposal, ledger `4f8c5d8f`, assigns source
capture and staging to Loader and transformation rules to a Python Transformer
hosted with C45. This ownership split fits the 4190 migration. Transformer
has no independent C115 grant. C45 retains scheduling and the Workbench and
Workspace boundary; C111 retains its catalog reads.

The proposal also sends write transactions through C115. The exact 4190
candidate's selected admission accepts named publication and Workbench
operations, not a generic C45 SQL transaction. Its `/database/write` route is
not an admitted selected C45 query seam. The proposal therefore cannot use
existing selected grants to perform in-place writes. It also conflicts with
the 4190 instruction that C115 opens completed generations read-only. Do not
activate that transaction path or infer a grant from the ownership proposal.

Extract the accepted `34ff806b` C59 logic with its authority and behavior:
`kernel_services/native_projection/native_projection.py` contains full and
delta Atom projection and the native Content schema;
`kernel_graph/projection_rows` derives source rows;
`kernel_services/realization_audit/realization_projection.py` owns Graph and
audit projection; `kernel_runtime/native_query_rebuild.py` selects scopes and
refresh; and `kernel_query/_result_lifecycle.py` owns Result
lifecycle. Extract SQL and policy from connection and Runtime ownership before
calling them from a Transformer. The 4190 candidate changes both native query
projection and rebuild relative to `34ff806b`; compare those changes and
preserve their admitted failure and settlement behavior.

The in-place write proposal is not the user direction for 4190. Python owns
the writer and closes each generation before C115 opens it read-only. Existing named
routes, grants and their controls stay in place until the replacement passes.
The private Atom generation and isolated Result-store controls do not prove
normal C117 routing, activation, Graph, audit or production compatibility.

### Ordered cutover and proof

1. Reconcile the C59, C45, C112 and C115 Draft Manifests with the named Python
   owner and read-only generation handoff. Record exact imports, query grants,
   exclusion controls and ownership of Result state. Do not activate a Draft.
2. Prove Python can create, checkpoint and close a generation; then prove a
   real C115 read-only query process can open it while an old reader remains
   pinned. Test attempted writes, changed identity, missing files, rollback,
   activation failure and owner crash. This is not yet proved by a file copy.
3. Move the smallest complete Atom/Header projection and one retained Result
   path to the Python owner. Through the normal C117/C116/C45 route, compare
   Current `34ff806b` and selected C115 on the same frozen input and SQL.
   Require Summary and non-Summary behavior, two readers across activation,
   stable old Page, new Result remap, explicit failure and exact cleanup.
4. Add Graph, audit, observations and full rebuild in dependency order. Verify
   startup/read overlap, actual watcher refresh, all affected Results and
   Workspace remaps on the exact frozen Project. Measure old/new generation,
   Result, DB/WAL/spill and owner resources through settlement. Preserve the
   earlier unknown Current all outcome and the separate 34ff baseline scope.
5. Once the complete Python replacement passes, remove old C115 transforms,
   routes, grants and obsolete fixtures in one reviewed cutover. Run matched
   Static and prospective authority on the exact source, then the required
   ordinary image, profiling and exact C63 gates. AN2 owns Local Release.

The first proof is intentionally a complete vertical slice, not a synthetic
C115 publication fixture. No existing receipt proves the immutable-generation
handoff or permits treating the superseded Rust full-size run as its proof.
