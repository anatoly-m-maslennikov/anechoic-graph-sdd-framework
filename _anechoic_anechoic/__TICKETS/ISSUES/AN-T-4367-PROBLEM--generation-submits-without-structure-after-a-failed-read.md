---
atom_family: TKT
atom_id: AN-T-4367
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

Generation submits without Structure after a failed read

## Claim

### Prose Claim

generation.py:254-276 turns HTTP, socket, and JSON errors into None; :244-251 submits a request without structure when this occurs. The failure is indistinguishable from non-reuse or stale generation.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation.py:273`.

## Resolution criteria

Inject a Structure read or decode failure. Verify the generation caller receives one explicit failure instead of a request without Structure.
