---
atom_family: TKT
atom_id: AN-T-4356
concern:
- subject: C61
  path: Project Structure.components
  relation: affects
container:
  component: C61
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Realization Graph treats failed Cargo manifest reads as absent metadata

## Claim

### Prose Claim

dependency_manifests.py:23-38 returns None for read or decode failure, and :41-58 and :65-70 treat it as absent metadata. rust_resolution.py:121-125 proceeds with an empty Cargo manifest, potentially producing incomplete resolution without diagnostic.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/dependency_manifests.py:38`.

## Resolution criteria

Inject an unreadable or malformed Cargo manifest. Verify the graph records the source path and failure instead of applying an empty manifest.
