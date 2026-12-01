---
atom_family: TKT
atom_id: AN-T-4168
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:57:52.567652+00:00'
---
## Summary

Remove child-to-ancestor imports in Orchestrator Beta (C68)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 0 implementation and 38 test occurrences.
Use the supported lifecycle and Orchestrator process entries and keep test fixtures in their owning Test Packages. Verify scheduling and lifecycle behavior.

The isolation Task is AN-T-4134. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C68.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.
