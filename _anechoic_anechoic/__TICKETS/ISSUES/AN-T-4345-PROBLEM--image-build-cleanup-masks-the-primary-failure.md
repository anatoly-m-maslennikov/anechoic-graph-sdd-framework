---
atom_family: TKT
atom_id: AN-T-4345
concern:
- subject: C81
  path: Project Structure.components
  relation: affects
container:
  component: C81
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:26:11.463423+00:00'
---

## Summary

Image build cleanup masks the primary failure

## Claim

### Prose Claim

runtime_support.py:222-239 suppresses cleanup exception; runtime_build.py:28-55 raises cleanup failure in finally if staging remains, replacing any active build exception and its caller-facing error.

Source `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_BUILD_IMAGE_C81/runtime_support.py:227`.

## Resolution criteria

Inject an image build error and a staging cleanup failure in the same invocation. Verify the build error remains visible and any retained staging is reported.
