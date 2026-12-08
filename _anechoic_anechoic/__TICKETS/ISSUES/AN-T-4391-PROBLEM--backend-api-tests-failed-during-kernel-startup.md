---
atom_family: TKT
atom_id: AN-T-4391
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

Backend API tests failed during Kernel startup

## Claim

### Prose Claim

Two Backend Tool API tests stopped at startup when the compiler rejected a Model reference in AN-S-2182@12 during RMED retirement.

## Evidence

- @thread:thr_86zjijbcaj#msg=225731
- @thread:thr_86zjijbcaj#msg=226062
- @thread:thr_86zjijbcaj#msg=226321

## Resolution criteria

The current Model compiled and registry tests passed; no cause or fix for the API test failures is established. The later registry retirement was authorized, and local MCP also returned an internal error.
