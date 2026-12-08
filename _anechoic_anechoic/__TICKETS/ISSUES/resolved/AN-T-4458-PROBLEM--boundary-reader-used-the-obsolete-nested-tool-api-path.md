---
atom_family: TKT
atom_id: AN-T-4458
container:
  component: C74
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C74
  path: Project Structure.components
  relation: affects
---

## Summary

Boundary reader used the obsolete nested Tool API path

## Claim

### Prose Claim

C74 reader temporarily used the obsolete nested runtime.io path.

## Evidence

- @thread:thr_8zxi7bmrvv#msg=328792
- @thread:thr_8zxi7bmrvv#msg=328906

## Resolution criteria

Run the focused formal check with the flat boundaries.io.server.tool_api declaration.
