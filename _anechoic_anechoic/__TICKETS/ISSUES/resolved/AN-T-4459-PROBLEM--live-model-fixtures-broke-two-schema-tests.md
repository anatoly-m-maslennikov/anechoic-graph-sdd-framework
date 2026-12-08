---
atom_family: TKT
atom_id: AN-T-4459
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

Live Model fixtures broke two schema tests

## Claim

### Prose Claim

Two schema tests failed on live Model fixtures and also failed on the preceding compiler path.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=46698
- @thread:thr_ubfg8ww4bq#msg=47013
- @thread:thr_ubfg8ww4bq#msg=47127

## Resolution criteria

Run the affected schema tests with the restored fixture.

Related work AN-T-4152.
