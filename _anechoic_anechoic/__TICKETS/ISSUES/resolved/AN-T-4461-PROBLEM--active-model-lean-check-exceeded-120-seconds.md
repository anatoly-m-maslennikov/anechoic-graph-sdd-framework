---
atom_family: TKT
atom_id: AN-T-4461
container:
  component: C75
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C75
  path: Project Structure.components
  relation: affects
---

## Summary

Active Model Lean check exceeded 120 seconds

## Claim

### Prose Claim

The Active Model check hit its 120-second Lean limit.

## Evidence

- @thread:thr_86zjijbcaj#msg=304343
- @thread:thr_86zjijbcaj#msg=304264
- @thread:thr_86zjijbcaj#msg=304700
- @thread:thr_86zjijbcaj#msg=304799

## Resolution criteria

Singleton proof optimization preserved 356 propositions and the negative check; all five Model functional tests, including Active Model, subsequently passed. One observed run does not prove a permanent performance bound.
