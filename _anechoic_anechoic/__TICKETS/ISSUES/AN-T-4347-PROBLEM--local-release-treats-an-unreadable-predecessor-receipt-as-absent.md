---
atom_family: TKT
atom_id: AN-T-4347
concern:
- subject: C63
  path: Project Structure.components
  relation: affects
container:
  component: C63
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Local release treats an unreadable predecessor receipt as absent

## Claim

### Prose Claim

release_support.py:169-198 treats OSError, invalid JSON, and path-validation failures as absent image; local_release_recovery.py:134-148 records prior_image as None when no predecessor exists, silently losing the observation failure.

Source `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_cleanup_ops/release_support.py:191`.

## Resolution criteria

Read a missing receipt and a present receipt that fails validation or read. Verify the release distinguishes absence from a failed read or validation.
