---
atom_family: TKT
atom_id: AN-T-4351
concern:
- subject: C35
  path: Project Structure.components
  relation: affects
container:
  component: C35
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Atom update performs custom rollback after a companion move fails

## Claim

### Prose Claim

native_update_publish.py:133-143 retains moved effects and errors but calls rollback after definite move failure; lines 90-95 and 144-153 also restore companion and roll back. This violates the no-custom-rollback policy.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates/native_update_publish.py:141`.

## Resolution criteria

Inject a companion move failure. Verify one error, reported partial or unknown effects, and no compensating move or delete.
