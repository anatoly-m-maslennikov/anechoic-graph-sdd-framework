---
atom_family: TKT
atom_id: AN-T-4451
container:
  component: C59
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C59
  path: Project Structure.components
  relation: affects
---

## Summary

Late Model rebuild failure left no runtime diagnostic

## Claim

### Prose Claim

The two-Project acceptance fixture reproduced a late rebuild rollback without a runtime diagnostic. The later direct SQL replay preserved the prior generation and recorded a diagnostic.

## Evidence

- @thread:thr_mbmyvgsbqh#msg=416 `AN-T-4184-baseline-pytest.log`
- @thread:thr_mbmyvgsbqh#msg=1100

## Resolution criteria

An injected late rebuild failure returns an explicit outcome and a readable retained diagnostic.
