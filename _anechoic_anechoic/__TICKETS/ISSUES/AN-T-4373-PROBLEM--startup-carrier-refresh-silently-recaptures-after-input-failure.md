---
atom_family: TKT
atom_id: AN-T-4373
concern:
- subject: C69
  path: Project Structure.components
  relation: affects
container:
  component: C69
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Startup carrier refresh silently recaptures after input failure

## Claim

### Prose Claim

refresh/refresh_carriers.py:60-101 maps errors from native_carrier_hashes, ticket delta or witness to None; refresh/native_refresh.py:308-315 then runs _capture_reusable without reporting the failed startup refresh. Normal non-applicability is mixed with operation failures.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_carriers.py:101`.

## Resolution criteria

Inject a carrier hash, delta, or witness failure. Verify startup reports the failed refresh without falling back to a second capture.
