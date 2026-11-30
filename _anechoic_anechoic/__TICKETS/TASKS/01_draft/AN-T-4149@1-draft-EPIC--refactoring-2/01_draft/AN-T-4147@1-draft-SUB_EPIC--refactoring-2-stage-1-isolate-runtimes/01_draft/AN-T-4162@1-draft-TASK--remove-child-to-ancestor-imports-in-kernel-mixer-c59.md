---
atom_family: TKT
atom_id: AN-T-4162
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-30T13:32:41.876688+00:00'
---
## Summary

Remove child-to-ancestor imports in Kernel Mixer (C59)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 28 implementation and 4 test occurrences.
Route Kernel imports to their defining Packages. Keep database, process, and schema behavior covered.

The isolation Task is AN-T-4152. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C59.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.
