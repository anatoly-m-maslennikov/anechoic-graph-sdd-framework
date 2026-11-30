---
atom_family: TKT
atom_id: AN-T-4165
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-30T13:36:27.981782+00:00'
---
## Summary

Remove child-to-ancestor imports in Single Actions (C31)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 45 implementation and 14 test occurrences.
Use the defining lifecycle, validation, and Entity Graph Packages. Preserve the tested action results and source checks.

The isolation Task is AN-T-4127. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C31.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.
