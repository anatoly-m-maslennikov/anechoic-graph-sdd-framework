---
atom_family: TKT
atom_id: AN-T-4448
container:
  component: C50
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C50
  path: Project Structure.components
  relation: affects
---

## Summary

Incompatible prebuilt Model could block startup

## Claim

### Prose Claim

Startup could stop when a cached Model was unreadable by the current compiler. The fix rebuilds an incompatible prebuilt Model.

## Evidence

- @thread:thr_86zjijbcaj#msg=247950

## Resolution criteria

Start with an incompatible prebuilt Model and verify the current compiler builds an admitted Model.
