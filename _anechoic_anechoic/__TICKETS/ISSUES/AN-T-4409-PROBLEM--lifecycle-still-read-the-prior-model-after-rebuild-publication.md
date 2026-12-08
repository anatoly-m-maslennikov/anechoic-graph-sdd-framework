---
atom_family: TKT
atom_id: AN-T-4409
container:
  component: C59
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C59
  path: Project Structure.components
  relation: affects
---

## Summary

Lifecycle still read the prior Model after rebuild publication

## Claim

### Prose Claim

The baseline acceptance test published a new edge on a successful retry while the lifecycle query returned the previous Model. The later rebuild pass needs to be matched to the exact lifecycle read assertion.

## Evidence

- @thread:thr_mbmyvgsbqh#msg=416 `AN-T-4184-baseline-pytest.log`

## Resolution criteria

After an admitted rebuild, query the lifecycle context and the published edge. Both must use the new Model and generation.
