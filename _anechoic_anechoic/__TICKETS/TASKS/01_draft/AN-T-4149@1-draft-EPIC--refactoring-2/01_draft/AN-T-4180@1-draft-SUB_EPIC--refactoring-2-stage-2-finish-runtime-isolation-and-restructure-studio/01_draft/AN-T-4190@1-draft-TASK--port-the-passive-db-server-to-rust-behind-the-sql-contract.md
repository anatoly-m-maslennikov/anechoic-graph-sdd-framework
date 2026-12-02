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
  updated_at: '2026-12-01T01:23:25.322990+00:00'
---
## Summary

Port the passive DB Server to Rust behind the SQL contract

## Work

- Port the passive DB Server after its SQL boundary is established.
- Retain the RO and RW library contract, DuckDB Project isolation, transactional publication, error receipts and query behavior.
- Profile the full path before selecting further Rust ports.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use the passive C115 DB Server API and the scoped C112 read and write
declarations and grants in the approved Drafts (`AN-S-5251@1-draft`,
`AN-S-5259@1-draft`, `AN-S-5260@1-draft`, `AN-S-5261@1-draft` at
`887c6d2bd9b82e962fe59877aa2014fd72047b8b`). Current is the default.

For explicit C115 selection, check the declared edges and exercise the
actual allowed and denied routes. Check Project, Runtime, caller, interface
and operation scope. Verify C45's named routes, C111's catalog and exact
Atom reads, and denial of frontend DB access.

Record the scope of isolated bounded replay separately from full-size
rollback and retry, Workbench SQL parity, full-path profiling and AN2
acceptance with the exact C63 receipt. Bind each result or open item to the
candidate and route.

## Definition of Done

- Compare the Python and Rust servers on the same frozen Projects and SQL operations. Check startup, concurrent reads, incremental refresh, rollback, and the existing Workbench SQL endpoints.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
