---
atom_family: TKT
atom_id: AN-T-4132
container:
  atom: AN-T-4108
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T12:06:03+00:00'
---

## Summary

Isolate the Spec Engine Runtime

## Work

Isolate C75 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep Model and Structure compilation and Formal Spec operations
available through named call contracts. Verify representative
build and Formal Spec requests.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls and peer policy pass cross-process checks,
  and its existing public behavior passes the relevant checks.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
