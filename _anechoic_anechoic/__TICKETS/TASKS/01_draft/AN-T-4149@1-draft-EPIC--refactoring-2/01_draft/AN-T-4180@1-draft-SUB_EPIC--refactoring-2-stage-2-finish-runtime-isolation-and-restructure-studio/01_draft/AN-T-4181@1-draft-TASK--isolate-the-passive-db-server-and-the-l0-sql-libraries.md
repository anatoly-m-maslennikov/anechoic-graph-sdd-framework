---
atom_family: TKT
atom_id: AN-T-4181
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T11:36:33.926749+00:00'
---
## Summary

Isolate the passive DB Server and the L0 SQL libraries

## Work

Keep DuckDB ownership and SQL execution in the Kernel. Consolidate existing read clients on AN-T-4173's Programmatic L0 RO library and add the RW library for authorized SQL writes and transactions. RO imports no Programmatic Component. RW may import only RO. Move Kernel-owned source rebuilds, lifecycle dispatch and publication policy to their declared owners.

Apply the storage boundaries in AN-T-4148. Only the DB Server's
Database File Adapter opens the live Project database. Use File
Reader, File Writer, Directory Reader, and Directory Writer for
Project filesystem operations outside the declared Source Loader
capture paths.
Record the owners and permitted consumers in the Component Manifests.
Add the report-only Static check for filesystem and database imports
outside the approved owners. Reuse Realization Graph capture.
Apply separate `RUNTIME_SCRATCH` and `PROJECT_MOUNT` channel grants.
Verify that scratch access stays in the owner's assigned root.
Verify that missing or mismatched Project, operation, or path grants
leave no file effects, including Project staging paths and locks.
Cover links out of scope and a copy or move whose source or
destination fails the grant check.

## Definition of Done

- Verify separate processes, read-only enforcement, Project selection, batch writes and rollback. Test that the Kernel runs with neither source capture nor the Orchestrator imported.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
