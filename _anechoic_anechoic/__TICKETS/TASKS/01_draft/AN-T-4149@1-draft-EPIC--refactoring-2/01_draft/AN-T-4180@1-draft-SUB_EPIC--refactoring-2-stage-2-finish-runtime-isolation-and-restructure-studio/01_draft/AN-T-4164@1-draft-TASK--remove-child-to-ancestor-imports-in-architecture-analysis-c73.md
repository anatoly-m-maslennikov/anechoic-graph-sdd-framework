---
atom_family: TKT
atom_id: AN-T-4164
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

Remove child-to-ancestor imports in Architecture Analysis (C73)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 0 implementation and 1 test occurrences.
Replace the C76 metrics test's ancestor import with the supported metrics entry. Keep the same assertions.

The isolation Task is AN-T-4126. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C73.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.
