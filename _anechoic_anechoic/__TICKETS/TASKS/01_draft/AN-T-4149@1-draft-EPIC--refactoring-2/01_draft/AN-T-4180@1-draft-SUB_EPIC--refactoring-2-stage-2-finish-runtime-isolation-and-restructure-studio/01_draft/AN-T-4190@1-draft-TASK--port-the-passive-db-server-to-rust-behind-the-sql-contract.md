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
  updated_at: '2026-12-01T21:57:50+00:00'
---
## Summary

Port the passive DB Server to Rust behind the SQL contract

## Work

- Port the passive DB Server after its SQL boundary is established.
- Retain the RO and RW library contract, DuckDB Project isolation, transactional publication, error receipts and query behavior.
- Profile the full path before selecting further Rust ports.

Build DB Kernel Beta as a separate Component alongside the Current Kernel.
Establish its multi-client boundary before AN-T-4200 closes. Keep Current
selected until a separate review approves selection or cutover. Preserve
retained Results, paging, DuckPGQ, generations, errors and normal C59 callers.

## Definition of Done

- Compare the Python and Rust servers on the same frozen Projects and SQL operations. Check startup, concurrent reads, incremental refresh, rollback, and the existing Workbench SQL endpoints.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
