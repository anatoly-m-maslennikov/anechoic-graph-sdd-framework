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

Port the passive DB Server to Rust behind the SQL contract

## Work

- Port the passive DB Server after its SQL boundary is established.
- Retain the RO and RW library contract, DuckDB Project isolation, transactional publication, error receipts and query behavior.
- Profile the full path before selecting further Rust ports.

## Staged C115 boundary

AN-T-4190 first qualifies C115 as an isolated DB Kernel Beta, then qualifies explicit selected-mode integration through the in-process DB RO and RW libraries. Current is the default. C115 has zero cross-Component code imports and exports and zero outbound Component calls.

In selected mode only, admit inbound requests through those libraries for the exact Project, caller and named operation. C45 has only the approved startup, Atom, Workbench/save and rebuild capabilities. C111 has only the approved lifecycle catalog RO operations. C21 and C46 have no DB adapter access or grants.

Its separate C45-only Atom audit grants are the singleton RO `atom_audit_basis` and RW `atom_audit_publication`.

Selected C115 is eligible only for observed Header schema mode 2. Use Current's effective Runtime Workbench setting, including its mode-2 default, and pin that setting at admission. Refuse explicit mode 1 before selected startup.

This later authority does not change AN-T-4200's C45 → Current C59 path or its historical release evidence. AN-T-4191 remains independent. AN-T-4190 retains its full parity and exact C63 acceptance requirements.

The Operator established the inbound boundary in @thread:thr_hxi6ijrbbr#msg=3921 and confirmed that DB adapters are libraries, not runtimes, in @thread:thr_hxi6ijrbbr#msg=3943. AN0's Stage 2 closure decision and approved grant scope are recorded at @thread:thr_ubfg8ww4bq#msg=162013.

## Definition of Done

- Compare the Python and Rust servers on the same frozen Projects and SQL operations. Check startup, concurrent reads, incremental refresh, rollback, and the existing Workbench SQL endpoints.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
