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
  updated_at: '2026-12-01T01:00:37.459494+00:00'
---
## Summary

Isolate the passive DB Server and the L0 SQL libraries

## Work

Keep DuckDB ownership and SQL execution in the Kernel. Consolidate existing read clients on AN-T-4173's Programmatic L0 RO library and add the RW library for authorized SQL writes and transactions. RO imports no Programmatic Component. RW may import only RO. Move Kernel-owned source rebuilds, lifecycle dispatch and publication policy to their declared owners.

## Definition of Done

- Verify separate processes, read-only enforcement, Project selection, batch writes and rollback. Test that the Kernel runs with neither source capture nor the Orchestrator imported.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
