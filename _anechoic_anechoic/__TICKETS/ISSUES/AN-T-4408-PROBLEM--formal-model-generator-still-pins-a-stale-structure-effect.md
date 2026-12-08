---
atom_family: TKT
atom_id: AN-T-4408
container:
  component: C50
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C50
  path: Project Structure.components
  relation: affects
---

## Summary

Formal Model generator still pins a stale Structure effect

## Claim

### Prose Claim

C50 has a stale C93 pin and effect name.

## Evidence

- @thread:thr_8zxi7bmrvv#msg=588019
- @thread:thr_8zxi7bmrvv#msg=588159

## Resolution criteria

Update the C93 reference and effect name and verify all three caller branches with the admitted Lean model.
