---
atom_family: TKT
atom_id: AN-T-4488
container:
  atom: AN-T-4321
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T16:20:35.219661+00:00'
---

## Summary

Distinguish subprocess shutdown from operation replay

## Acceptance

Classify a repeated wait only when the same proven process handle is being reaped after escalation. Exercise true relaunch and unknown termination outcome.
