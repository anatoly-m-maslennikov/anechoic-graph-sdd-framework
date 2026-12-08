---
atom_family: TKT
atom_id: AN-T-4340
concern:
- subject: C27
  path: Project Structure.components
  relation: affects
container:
  component: C27
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:07:15.151319+00:00'
---

## Summary

Interrupted release omits its effect status

## Claim

### Prose Claim

KeyboardInterrupt returns a failed result with exit status 130. The result omits effect status even when the release may already have changed state.

Source `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RELEASE_C27__shared.py:171`.

## Resolution criteria

Interrupt a release after a known effect and while an effect is uncertain. Verify exit status 130 and a result that reports the known effect or its unknown status.
