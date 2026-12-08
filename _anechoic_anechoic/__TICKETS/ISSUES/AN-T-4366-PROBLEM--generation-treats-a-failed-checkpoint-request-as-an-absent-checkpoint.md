---
atom_family: TKT
atom_id: AN-T-4366
concern:
- subject: C68
  path: Project Structure.components
  relation: affects
container:
  component: C68
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Generation treats a failed checkpoint request as an absent checkpoint

## Claim

### Prose Claim

generation/generation.py:162-176,197-199 converts socket, HTTP and decoding failures to the same None as an unavailable checkpoint; generation/worker/generation_worker.py:202-215 uses None for generation recovery, and generation/generation_flow.py:103-120 likewise accepts it without error.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation.py:199`.

## Resolution criteria

Inject a checkpoint transport or decoding failure. Verify the caller sees it separately from the normal no-checkpoint outcome.
