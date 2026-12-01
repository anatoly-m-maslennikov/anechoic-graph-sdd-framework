---
atom_family: TKT
atom_id: AN-T-4183
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:06:05.574694+00:00'
---
## Summary

Migrate Project tables and views to the AN-T-4179 data roles

## Work

Implement AN-T-4179 under the existing AN-T-3463 data-pipeline Epic by linkage. Map every Current table and view to a target or retirement. Migrate ontology, src, stg, int, mrt, biz, ops and Workbench result data, and preserve required main compatibility views. Inventory scope_units and implementation_objects callers before retirement. Preserve Work Journal durability, saved SQL, Workbench result identities and DuckPGQ registration.

## Definition of Done

- Compare old and new SQL results and schema discovery. Verify full and incremental Atom and Package rows, graph edges, issue routing, stable import occurrences and Package attribution. Verify DuckPGQ registration and traversal.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
