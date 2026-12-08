---
atom_family: TKT
atom_id: AN-T-4372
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

Carrier refresh hides Ticket delta capture errors

## Claim

### Prose Claim

refresh_carriers.py:22-46 maps capture_ticket_delta exceptions to None. native_refresh.py:284-295 treats None as no delta and proceeds to artifact input checks or graph refresh, without reporting the capture error. Other callers include worker_runtime.py:182 and warm_worker.py:88.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_carriers.py:40`.

## Resolution criteria

Inject a Ticket delta capture error. Verify carrier refresh reports the error separately from a no-delta outcome.
