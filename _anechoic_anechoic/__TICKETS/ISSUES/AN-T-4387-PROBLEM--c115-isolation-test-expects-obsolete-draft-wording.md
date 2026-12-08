---
atom_family: TKT
atom_id: AN-T-4387
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C14
  path: Project Structure.components
  relation: affects
---

## Summary

C115 isolation test expects obsolete Draft wording

## Claim

### Prose Claim

The DB Kernel isolation test requires wording that forbids generic writes and transactions. The current AN-S-5261 Draft describes admitted write SQL and owner transactions. The assertion fails on amm/dev d130695257.

## Evidence

- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/tests/test_isolation.py:165`
- @thread:thr_4p8dfei8gs `qualification/focused-rerun.log`

## Resolution criteria

Align the assertion with the admitted C115 contract and rerun test_declared_boundary_and_identity on amm/dev.
