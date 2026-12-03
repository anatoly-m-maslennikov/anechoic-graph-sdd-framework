---
atom_family: TKT
atom_id: AN-T-4180
container:
  atom: AN-T-4149
priority: 2
context:
  template: task
  label: Sub-epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T15:04:55.710869+00:00'
---
## Summary

Refactoring 2 stage 2 - finish runtime isolation and restructure Studio

## Objective

Finish the open Stage 1 work and migrate Studio to the runtime boundaries in AN-T-4148. Use the per-Project database layout and publication rules from AN-T-4179.

## Work

Carry over the unfinished isolation tasks with their existing Refs and verification criteria. Implement the remaining runtime and database changes in separate child Tasks. Keep the order of the Model, Rust Atom Loader, Realization Graph and Runtime Call Graph work.

## Task order

Finish these carried-over Tasks in order. Confirm a successful C63 Local
Release and review the next Task before starting it.

1. AN-T-4139 · Support Runtime and peer boundaries in the Model and Spec Engine
2. AN-T-4151 · Promote the Rust Atom Loader to the main Studio load path
3. AN-T-4140 · Move the Realization Graph to Rust and add the Call Graph
4. AN-T-4141 · Fix Runtime calls against the admitted Component Model
5. AN-T-4162 · Remove child-to-ancestor imports in Kernel Mixer (C59)
6. AN-T-4163 · Remove child-to-ancestor imports in Kernel Mixer Beta (C67)
7. AN-T-4164 · Remove child-to-ancestor imports in Architecture Analysis (C73)
8. AN-T-4165 · Remove child-to-ancestor imports in Single Actions (C31)
9. AN-T-4166 · Remove child-to-ancestor imports in Spec Engine (C75)
10. AN-T-4167 · Remove child-to-ancestor imports in Workers Beta (C69)
11. AN-T-4168 · Remove child-to-ancestor imports in Orchestrator Beta (C68)
12. AN-T-4169 · Remove child-to-ancestor imports in IWE Console (C43)

Implement the target runtime and database changes in this order.

1. AN-T-4181 · Isolate the passive DB Server and the L0 SQL libraries
2. AN-T-4182 · Stage Project source facts and generations in DuckDB
3. AN-T-4200 · Deliver Atom changes through the shared Rust watcher
4. AN-T-4201 · Route Rust watcher events to the Realization source loader
5. AN-T-4183 · Migrate Project tables and views to the AN-T-4179 data roles
6. AN-T-4184 · Publish Project generations atomically and recover ingestion issues
7. AN-T-4185 · Drive Model and Structure rebuilds from formal hashes in DuckDB
8. AN-T-4186 · Separate Realization Graph building from Console and Code Analysis
9. AN-T-4187 · Unify Studio API routing and retire API Mixer Beta
10. AN-T-4190 · Port the passive DB Server to Rust behind the SQL contract
11. AN-T-4188 · Retire the superseded Model and Concern Tree command entries
12. AN-T-4191 · Retire legacy Atom lifecycle tools and superseded Single Actions
13. AN-T-4189 · Qualify shared Projects through real Studio interfaces

The Operator approved this execution order for the remaining work:
AN-T-4190 → AN-T-4188 → AN-T-4191 → AN-T-4189.

AN-T-4190 first qualifies C115 as an isolated DB Kernel Beta, then qualifies explicit selected-mode integration through the in-process DB RO and RW libraries. Current is the default. C115 has zero cross-Component code imports and exports and zero outbound Component calls.

In selected mode only, admit inbound requests through those libraries for the exact Project, caller and named operation. C45 has only the approved startup, Atom, Workbench/save and rebuild capabilities. C111 has only the approved lifecycle catalog RO operations. C21 and C46 have no DB adapter access or grants.

Standalone controls may use the separate C45-only singleton grants RO `atom_audit_basis` and RW `atom_audit_publication`. Normal selected startup issues neither grant.

Native Current and selected mode use only `content.summary` on this basis. Generalized declared Content and background Atom audit remain open within the AN-S-2565 and CA-D-715 Spec scope. Standalone controls do not qualify those production paths.

Selected C115 is eligible only for observed Header schema mode 2. Use Current's effective Runtime Workbench setting, including its mode-2 default, and pin that setting at admission. Refuse explicit mode 1 before selected startup.

This later authority does not change AN-T-4200's C45 → Current C59 path or its historical release evidence. AN-T-4191 remains independent. AN-T-4190 retains its full parity and exact C63 acceptance requirements.

The Operator established the inbound boundary in @thread:thr_hxi6ijrbbr#msg=3921 and confirmed that DB adapters are libraries, not runtimes, in @thread:thr_hxi6ijrbbr#msg=3943. AN0's Stage 2 closure decision and approved grant scope are recorded at @thread:thr_ubfg8ww4bq#msg=162013.

AN-T-4173 owns the direct Atom lifecycle Tools. Use its L0 RO and L1
File Reader and Writer libraries. AN-T-3463 owns the wider DuckDB
pipeline Epic. Use AN-T-4179 for the Project data roles and publication
semantics implemented here.

The referenced design is AN-T-4179@1, the Spec Proposal in the AN-T-3463 ASSETS path. Its exact carrier is Git blob `2b6a70acac6761e0a174073b5cd0957da84f5afd`, SHA-256 `bd62d9fa6a92fcd6de470789bc34de10ec0cad0e8f5c732c7c6fe1000887d7a8`, from primary checkpoint `8c1fe9d9f99c3372f9f57fa5a27b0c532b1e3e62`.

This Sub-epic incorporates its Project data-role and publication rules. AN-T-4183 and AN-T-4184 record their own evidence scopes. The carrier retains its proposal status; its inclusion does not accept the wider AN-T-3463 Epic or establish completion of remaining Tasks.

## Spec validation and evidence

Use this flow for new or remaining work. The 21 delivered Tasks and their
recorded evidence stand. Use each Task's existing acceptance criteria.

1. At intake, pin the accepted baseline and governing Spec revisions. The
   Task owner supplies the pins and contradictions to AN0. Review scope,
   authority and acceptance evidence with AN0 before implementation.
   AN0 reviews and fixes all Specs and owns interpretation and authority
   decisions. The Task owner implements and validates against the Specs
   that AN0 reviewed or corrected.
2. Use one compact Task ledger with a row per existing requirement. Record
   the requirement, relevant check, exact pin and evidence status. Where
   applicable, use C61, compiled Structure and Code Access to confirm
   realized and forbidden edges. Use routed controls to establish runtime
   outcomes. Treat prose and compilation as declaration and build checks.
3. Compare Static early with the dependency-complete baseline in the same
   configuration. Separate inherited findings from new or worsened findings.
   Keep existing thresholds and report existing exceptions as recorded.
   Batch related test-only changes. Preserve test IDs and coverage where
   applicable.
4. Re-run the evidence affected by the diff. For test-only changes, re-run
   collection and the affected fixtures. For authority or dispatch changes,
   re-run the exact compile and Code Access checks and the affected routed
   controls. When required, qualify the largest representative workload
   early with AN2 under existing host safeguards.
5. One owner per Task executes the work and hands it off. For AN1 review,
   bind required evidence and remaining gaps to the exact candidate and
   route. AN1 reviews and authorizes the exact guarded merge. AN2 owns the
   execution window, packaged release and exact C63 receipt as already
   required. Record the scope of formal, bounded fixture, full-size and
   packaged checks separately.

## Failure handling for remaining Tasks

A failed invocation ends with one explicit error to its caller when the
reply can be delivered. If the transport fails after possible dispatch,
keep the existing unknown outcome and diagnostics when the result cannot
be confirmed. Do not invent an error receipt.

The failing request must not start an automatic retry or switch to a
fallback route, even if delivery fails. A caller can start a later attempt
as a separate invocation under normal admission.

Record the invocation, its route and the explicit error. Verify that the
failed invocation ended without a retry or fallback. Apply this proof to
AN-T-4190, AN-T-4188, AN-T-4191 and AN-T-4189. Omit rollback
demonstrations from product acceptance.

Keep existing source safeguards, including transaction atomicity, cleanup
and publication protections. If a governing Spec conflicts with this Task
wording, give AN0 the exact revision and clause. AN0 owns Spec corrections.

## Definition of Done

- Open Stage 1 Tasks are tracked here with their original Refs and evidence.
- The API Backend, source loaders, builders, and passive DB Server follow the contracts in AN-T-4148.
- Retain the database migration, publication and recovery safeguards in
  AN-T-4179. Keep accepted evidence and the unaffected checks, including
  issue routing and Project separation.
- For the four remaining Tasks, use [Failure handling for remaining Tasks](#failure-handling-for-remaining-tasks)
  in place of AN-T-4179's forced-abort, rollback and retry demonstration.
- Record the exact source and successful C63 Local Release receipt for each delivered Task.
