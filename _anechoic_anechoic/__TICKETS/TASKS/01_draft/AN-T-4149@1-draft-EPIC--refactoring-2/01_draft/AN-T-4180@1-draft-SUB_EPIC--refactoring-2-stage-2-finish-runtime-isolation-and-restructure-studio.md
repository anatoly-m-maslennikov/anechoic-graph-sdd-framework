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
10. AN-T-4188 · Retire the superseded Model and Concern Tree command entries
11. AN-T-4191 · Retire legacy Atom lifecycle tools and superseded Single Actions
12. AN-T-4189 · Qualify shared Projects through real Studio interfaces
13. AN-T-4190 · Port the passive DB Server to Rust behind the SQL contract

The Operator approved this execution order for the remaining work:
AN-T-4190 → AN-T-4188 → AN-T-4191 → AN-T-4189.

AN-T-4190 owns the isolated DB Kernel Beta (C115). C115 has no
cross-Component imports, calls, grants, or selection in either direction.
AN-T-4200 uses only C45 and the Current Kernel (C59) for watcher
delivery and public queries.

AN-T-4173 owns the direct Atom lifecycle Tools. Use its L0 RO and L1
File Reader and Writer libraries. AN-T-3463 owns the wider DuckDB
pipeline Epic. Use AN-T-4179 for the Project data roles and publication
semantics implemented here.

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

## Definition of Done

- Open Stage 1 Tasks are tracked here with their original Refs and evidence.
- The API Backend, source loaders, builders, and passive DB Server follow the contracts in AN-T-4148.
- Project database migration, publication, and recovery pass the checks in AN-T-4179.
- Record the exact source and successful C63 Local Release receipt for each delivered Task.
