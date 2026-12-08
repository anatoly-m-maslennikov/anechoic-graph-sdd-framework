---
atom_family: TKT
atom_id: AN-T-4382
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

Source capture ignores errors reading Git exclusion rules

## Claim

### Prose Claim

SOURCE_CAPTURE__shared.py:133-164 suppresses every OSError reading configured Git ignore filters, including permission and I/O failures, then _discover at 193-215 filters candidates using the incomplete manager and returns normal results. Missing optional ignore files are expected, but other failures can silently include ignored sources.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/SOURCE_CAPTURE__shared.py:149`.

## Resolution criteria

Inject a permission error reading a configured Git exclusion filter. Verify capture reports the failed filter without returning an apparently complete inventory.
