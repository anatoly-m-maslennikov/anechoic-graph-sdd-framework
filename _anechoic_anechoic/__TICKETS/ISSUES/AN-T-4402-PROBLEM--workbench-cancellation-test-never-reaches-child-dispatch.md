---
atom_family: TKT
atom_id: AN-T-4402
container:
  component: C43
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C43
  path: Project Structure.components
  relation: affects
---

## Summary

Workbench cancellation test never reaches child dispatch

## Claim

### Prose Claim

The cancellation test times out waiting for the child start event before it can exercise cancellation. Terra reproduced the earlier failure on amm/dev d130695257. The cause of the missing dispatch remains open.

## Evidence

- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query/test_project_tool_session.py:156`
- @thread:thr_4p8dfei8gs `qualification/focused-rerun.log:73`

## Resolution criteria

Run the exact cancellation test on amm/dev. Verify the child reaches dispatch before cancellation and the test checks the terminal outcome.
