---
atom_family: TKT
atom_id: AN-T-4360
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

Workbench retries startup archive publication after Manifest change

## Claim

### Prose Claim

workbench_queries/execution/kernel_client.py:299-312 catches NativeManifestChanged, refreshes manifest and calls _publish_watched_atoms again; :314-343 constructs and publishes capture. Failure is replayed automatically rather than surfaced to caller.

Observed in pilot commit a310911d4c at `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:308`.

## Resolution criteria

Inject NativeManifestChanged during startup archive publication. Verify one submission and one explicit failure.

## Resolution

The startup archive handler submits once, reports failure, and requires explicit recovery. Fault injection against the merged method observed one submission across the first failure and the following refusal.

Current source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:1423`.
