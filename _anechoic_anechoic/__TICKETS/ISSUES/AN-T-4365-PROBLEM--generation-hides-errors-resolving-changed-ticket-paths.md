---
atom_family: TKT
atom_id: AN-T-4365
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

Generation hides errors resolving changed Ticket paths

## Claim

### Prose Claim

generation.py:121-129 converts OSError, ValueError or RuntimeError from resolution/lstat to None; ticket_delta_paths:95-98 propagates None. generation_flow.py:187-204 passes None to _attempt_generation, proceeding without surfacing the exception and abandoning the path-specific delta.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation.py:129`.

## Resolution criteria

Inject a Ticket path read or resolution error. Verify one explicit error instead of an unexplained switch away from delta generation.
