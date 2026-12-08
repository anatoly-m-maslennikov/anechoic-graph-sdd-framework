---
atom_family: TKT
atom_id: AN-T-4452
container:
  component: C63
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C63
  path: Project Structure.components
  relation: affects
---

## Summary

Console browser gate waited for obsolete behavior

## Claim

### Prose Claim

The packaged browser test waited for a Summary edit refusal after Draft edits became allowed, blocking release.

## Evidence

- @thread:thr_5je2jn33zw#msg=645747
- @thread:thr_5je2jn33zw#msg=651711
- @thread:thr_5je2jn33zw#msg=651864
- @thread:thr_5je2jn33zw#msg=653071

## Resolution criteria

The test was corrected and later reported passing in the image suite; an earlier mismatch may reflect the same evolving test flow.
