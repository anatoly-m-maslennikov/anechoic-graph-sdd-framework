---
atom_family: TKT
atom_id: AN-T-4359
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

Workbench retries watched Atom publication after Manifest change

## Claim

### Prose Claim

kernel_client.py:277-287 catches NativeManifestChanged, refreshes manifest, and repeats _publish_watched_atoms(pending) in the same invocation. _apply_atom_events is called at :237; other errors at :294-297 leave pending events and only log a warning.

Observed in pilot commit a310911d4c at `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:287`.

## Resolution criteria

Inject NativeManifestChanged during watched Atom publication. Verify the invocation submits once and reports the rejection.

## Resolution

The watched Atom handler submits once and lets NativeManifestChanged reach its caller. Fault injection against the merged method observed one submission and the explicit rejection.

Current source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:1398`.
