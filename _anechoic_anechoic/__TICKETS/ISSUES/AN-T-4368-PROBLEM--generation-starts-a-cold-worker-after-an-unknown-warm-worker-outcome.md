---
atom_family: TKT
atom_id: AN-T-4368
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

Generation starts a cold worker after an unknown warm worker outcome

## Claim

### Prose Claim

generation/worker/warm_worker.py:69-97 returns None for transport and reply errors even after send and acceptance; generation_worker_capture.py:211-228 treats None as unavailable, and :169-195 runs a cold worker. The first worker outcome may be unknown when work is repeated.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/worker/warm_worker.py:97`.

## Resolution criteria

Interrupt the warm worker response after acceptance. Verify one explicit unknown-outcome error and no cold-worker invocation.
