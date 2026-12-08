---
atom_family: TKT
atom_id: AN-T-4406
container:
  component: C46
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C46
  path: Project Structure.components
  relation: affects
---

## Summary

Save View times out after pending view update

## Claim

### Prose Claim

The failed trace showed pending view_update and no view_save request before the assertion. Mocked delay reproduced the symptom on base and candidate; a shared lock cause was not proven.

## Evidence

- @thread:thr_t5h2rw3hbz#msg=2614

## Resolution criteria

Repeat the saved-view flow against the same fixture. Observe the view_save dispatch and retain the action outcome when a prerequisite remains pending.
