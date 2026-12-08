---
atom_family: TKT
atom_id: AN-T-4361
concern:
- subject: C43
  path: Project Structure.components
  relation: affects
container:
  component: C43
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:26:11.463423+00:00'
---

## Summary

Workbench resubmits a rebuild after Manifest change

## Claim

### Prose Claim

kernel_client.py:405-411 catches NativeManifestChanged, refreshes, and repeats _publish_rebuild; :413-430 performs rebuild basis and publication. :455-483 maps a server error response to NativeManifestChanged. The invocation receives no error if replay succeeds.

Observed in pilot commit a310911d4c at `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:411`.

## Resolution criteria

Inject NativeManifestChanged during rebuild publication. Verify one submission and one explicit failure.

## Resolution

The legacy rebuild entry submits once and reports a Manifest change. Fault injection against the merged method observed one submission and the explicit rejection. The typed route reads its basis and publishes once.

Current source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:1692`.
