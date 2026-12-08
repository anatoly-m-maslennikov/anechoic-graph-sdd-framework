---
atom_family: TKT
atom_id: AN-T-4445
container:
  component: C45
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C45
  path: Project Structure.components
  relation: affects
---

## Summary

Relay test callback signature fixed

## Claim

### Prose Claim

The callback required full while the caller omitted it.

## Evidence

- @thread:thr_ubfg8ww4bq `stage2-4200-9fb404-c45-tests.log:141`
- @thread:thr_ubfg8ww4bq `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query/test_rust_event_relay.py:293`

## Resolution criteria

Run the relay case that omits full and verify the callback accepts the call with the declared default.
