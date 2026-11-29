---
atom_family: TKT
atom_id: AN-T-4125
container:
  atom: AN-T-4108
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T14:13:25+00:00'
---

## Summary

Isolate the Codex Hook Runtime

## Work

Isolate C49 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep the local Hook entry point and its event and result contracts.
Exercise an admitted Hook invocation.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
