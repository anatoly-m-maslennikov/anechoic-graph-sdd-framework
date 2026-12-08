---
atom_family: TKT
atom_id: AN-T-4381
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

Web import lookup treats dependency path I/O failures as unresolved imports

## Claim

### Prose Claim

_dependency_file turns every OSError resolving an anchor into None (web_imports.py:117-129); lookup_web returns unresolved at 219-221, so permission or I/O failure is indistinguishable from an ordinary unresolved import.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/web_imports.py:129`.

## Resolution criteria

Inject a permission error resolving a package manifest. Verify the graph reports that read issue separately from an unresolved package.
