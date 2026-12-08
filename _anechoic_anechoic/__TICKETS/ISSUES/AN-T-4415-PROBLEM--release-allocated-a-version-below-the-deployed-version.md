---
atom_family: TKT
atom_id: AN-T-4415
container:
  component: C63
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C63
  path: Project Structure.components
  relation: affects
---

## Summary

Release allocated a version below the deployed version

## Claim

### Prose Claim

The release read 0.4.4.77 from an installed record and allocated 0.4.4.78 while production served 0.5.0.

## Evidence

- @thread:thr_5je2jn33zw#msg=651711
- @thread:thr_5je2jn33zw#msg=651740
- @thread:thr_5je2jn33zw#msg=651746

## Resolution criteria

Historical mismatch established; user explicitly said the version number did not matter. No current fix or deployment regression verified.
