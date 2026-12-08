---
atom_family: TKT
atom_id: AN-T-4327
container:
  atom: AN-T-4321
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T08:00:31.927970+00:00'
---

## Summary

Check runtime traces against Lean Solutions

## Work

Check observed calls, receipts, and effects against Lean transitions. Use actual DB or file read-back when a claim depends on an external effect. Demonstrate that an out-of-order or missing effect fails the check. Check the terminal error and any retry or custom undo against the Epic failure rules.
