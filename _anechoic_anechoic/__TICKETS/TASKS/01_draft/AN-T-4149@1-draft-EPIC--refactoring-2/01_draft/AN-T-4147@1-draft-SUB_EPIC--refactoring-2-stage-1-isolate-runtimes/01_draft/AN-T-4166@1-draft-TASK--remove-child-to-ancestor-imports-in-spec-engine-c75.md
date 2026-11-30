---
atom_family: TKT
atom_id: AN-T-4166
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-30T13:37:47.463268+00:00'
---
## Summary

Remove child-to-ancestor imports in Spec Engine (C75)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 15 implementation and 57 test occurrences.
Resolve Model Generator, Model Validation, and Formal Specification imports through their defining Packages. Run the relevant Lean and host tests.

The isolation Task is AN-T-4132. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C75.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.
