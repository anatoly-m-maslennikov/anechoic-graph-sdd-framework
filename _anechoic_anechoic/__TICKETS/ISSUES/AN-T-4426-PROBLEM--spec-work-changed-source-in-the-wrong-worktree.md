---
atom_family: TKT
atom_id: AN-T-4426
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

Spec work changed source in the wrong worktree

## Claim

### Prose Claim

Three source files and an empty virtual environment were created in another worktree.

## Evidence

- @thread:thr_8zxi7bmrvv#msg=314887
- @thread:thr_8zxi7bmrvv#msg=316341

## Resolution criteria

Verify the owning worktree against the requested target before the first write. Confirm disposition of the three source changes and empty virtual environment using the bounded reverse patch and owner checkout.
