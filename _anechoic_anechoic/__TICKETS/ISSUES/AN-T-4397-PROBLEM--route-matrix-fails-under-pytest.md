---
atom_family: TKT
atom_id: AN-T-4397
container:
  component: C35
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C35
  path: Project Structure.components
  relation: affects
---

## Summary

Route matrix fails under pytest

## Claim

### Prose Claim

The grid accesses unittest result.failures on a pytest TestCaseFunction, raising AttributeError before exercising the grid.

## Evidence

- @thread:thr_ubfg8ww4bq `stage1-4127-tools-tests-final.log:210`
- @thread:thr_7yqbh46scx `repo-gates-lifecycle-route.log:95`
- @thread:thr_ubfg8ww4bq `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_TOOLS__tests/lifecycle/routing/test_lifecycle_route_matrix.py:261`

## Resolution criteria

Run the route grid under the supported pytest entry point. Verify all grid cases run without using unittest-only result fields.
