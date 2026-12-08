---
atom_family: TKT
atom_id: AN-T-4339
concern:
- subject: C59
  path: Project Structure.components
  relation: affects
container:
  component: C59
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:26:11.463423+00:00'
---

## Summary

Kernel projection retries a failed source capture

## Claim

### Prose Claim

After NativeManifestChanged, the projection refresh resolves the Project Manifest and starts capture again in the same invocation. An injected failure produced two capture calls and the first error did not reach the caller.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_runtime/native_query_projection.py:628`.

## Resolution criteria

Inject NativeManifestChanged. Verify a single capture call and one explicit failure for that invocation.
