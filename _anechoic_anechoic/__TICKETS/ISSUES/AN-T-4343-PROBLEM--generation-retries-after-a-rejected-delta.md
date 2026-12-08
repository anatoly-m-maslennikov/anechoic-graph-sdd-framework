---
atom_family: TKT
atom_id: AN-T-4343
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

Generation retries after a rejected delta

## Claim

### Prose Claim

On DeltaRequiresReconciliation, generation removes checkpoint fields from the witness and starts a second attempt for the same target. An injected rejection produced two attempts and returned success.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation_flow.py:221`.

## Resolution criteria

Inject DeltaRequiresReconciliation into an attempt with a reuse witness. Verify a single generation attempt and one explicit failure.
