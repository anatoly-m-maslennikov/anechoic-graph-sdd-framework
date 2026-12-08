---
atom_family: TKT
atom_id: AN-T-4375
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

Refresh hides signature job failures behind optional reuse

## Claim

### Prose Claim

refresh_inputs.py:108-116 converts signature job OSError or ValueError to None, then :135-148 returns None; native_refresh.py:290-293 treats it as unavailable reuse and worker_generation.py:231-249 can continue a build without a caller error.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_inputs.py:116`.

## Resolution criteria

Inject a signature job I/O or validation error. Verify the failed job is reported separately from an unavailable reuse candidate.
