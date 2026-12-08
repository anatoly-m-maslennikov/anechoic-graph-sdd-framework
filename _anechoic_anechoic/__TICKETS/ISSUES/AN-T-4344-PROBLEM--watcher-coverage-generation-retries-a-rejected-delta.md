---
atom_family: TKT
atom_id: AN-T-4344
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
  updated_at: '2026-12-08T13:07:15.151319+00:00'
---

## Summary

Watcher coverage generation retries a rejected delta

## Claim

### Prose Claim

Watcher coverage recovery catches DeltaRequiresReconciliation and starts another generation attempt for the same target with the checkpoint removed.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/worker/generation_worker.py:217`.

## Resolution criteria

Inject DeltaRequiresReconciliation into watcher coverage generation. Verify a single generation attempt and one explicit failure.
