---
atom_family: TKT
atom_id: AN-T-4428
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C14
  path: Project Structure.components
  relation: affects
---

## Summary

Full-project Archive projection refresh exceeds result cap

## Claim

### Prose Claim

Full-project Archive fails in Native::refresh_staged after basis and seal, leaving 94 paths pending; the repair is bounded paging inside projection refresh.

## Evidence

- @thread:thr_g5kf2jqvdc#msg=452
- @thread:thr_g5kf2jqvdc#msg=965

## Resolution criteria

Sealed baseline failed after basis and seal; 94 paths stayed pending. Subsequent focused replay passed with bounded paging in the publication transaction; integrated release status not established.

Related work AN-T-4190.
