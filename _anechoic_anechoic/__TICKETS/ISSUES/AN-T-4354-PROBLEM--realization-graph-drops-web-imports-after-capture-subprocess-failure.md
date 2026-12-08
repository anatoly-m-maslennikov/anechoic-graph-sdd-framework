---
atom_family: TKT
atom_id: AN-T-4354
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

Realization Graph drops web imports after capture subprocess failure

## Claim

### Prose Claim

SOURCE_CAPTURE/web_imports.py:48-80 converts subprocess failure or malformed response to None; capture_web:268-271 returns without error; SOURCE_CAPTURE__shared.py:373-380 returns retained sources, potentially missing web imports.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/web_imports.py:80`.

## Resolution criteria

Inject a failed subprocess or malformed reply. Verify capture reports the failure and identifies any incomplete import data.
