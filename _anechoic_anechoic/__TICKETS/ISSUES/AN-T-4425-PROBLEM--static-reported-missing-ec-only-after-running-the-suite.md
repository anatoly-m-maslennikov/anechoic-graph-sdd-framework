---
atom_family: TKT
atom_id: AN-T-4425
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

Static reported missing ec only after running the suite

## Claim

### Prose Claim

One Static check failed after 69 tests because the pinned EditorConfig checker was absent from PATH.

## Evidence

- @thread:thr_5je2jn33zw#msg=668065
- @thread:thr_5je2jn33zw#msg=668226
- @thread:thr_5je2jn33zw#msg=672321

## Resolution criteria

AN-T-4170 was created for early tool resolution; this exchange reports a Ticket only, not implementation. The user later removed line-length checking, so current applicability is unverified.

Related work AN-T-4170.
