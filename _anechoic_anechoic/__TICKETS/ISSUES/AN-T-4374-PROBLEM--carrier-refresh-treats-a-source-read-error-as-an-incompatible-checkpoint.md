---
atom_family: TKT
atom_id: AN-T-4374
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

Carrier refresh treats a source read error as an incompatible checkpoint

## Claim

### Prose Claim

refresh_carriers.py:203-212 turns OSError and UnrepresentableCarrierDelta into the same None. native_refresh.py:41-66 returns None for non-archive or incompatible for archive, so a failed required read is conflated with unavailable incremental reuse.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_carriers.py:212`.

## Resolution criteria

Compare an injected read error with an incompatible checkpoint. Verify the read error reaches the caller and the ordinary incompatibility keeps its declared behavior.
