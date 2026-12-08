---
atom_family: TKT
atom_id: AN-T-4352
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

Spec archive publication hides a failed compensating delete

## Claim

### Prose Claim

native_spec_archive_publication.py:58-80 writes destination, then on source remove errors calls _restore_spec_after_failed_removal and returns recorded effects/errors. Lines 156-176 conditionally remove the new destination as rollback; exceptions from this rollback are silently discarded.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates/spec/native_spec_archive_publication.py:176`.

## Resolution criteria

Fail source removal after archive creation. Verify the result identifies the retained or uncertain archive and skips application rollback.
