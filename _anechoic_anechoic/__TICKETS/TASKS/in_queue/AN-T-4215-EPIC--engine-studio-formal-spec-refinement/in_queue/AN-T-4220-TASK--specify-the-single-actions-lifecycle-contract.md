---
atom_family: TKT
atom_id: AN-T-4220
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-02T22:29:37+00:00'
---
## Summary

Specify the Single Actions lifecycle contract

## Finding

C31 AN-S-3071@7 names task_lifecycle and its authorized reads and writes but has no embedded Component Contract or exact Solution. C16 describes a broader native Atom lifecycle guarantee.

## Done when

Specify admitted Request classes, pin checking, refusal and effect receipts at the C31 boundary. Keep the separate C111 Atom path and pending AN-T-4191 retirement from expanding C31 authority.
