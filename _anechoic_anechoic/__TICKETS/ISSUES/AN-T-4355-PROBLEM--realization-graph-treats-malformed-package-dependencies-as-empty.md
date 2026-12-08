---
atom_family: TKT
atom_id: AN-T-4355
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

Realization Graph treats malformed package dependencies as empty

## Claim

### Prose Claim

web_imports.py:83-110 maps package.json read/JSON errors to empty dependencies. Callers :208-210 and :249-257 treat missing membership as no external package or unresolved import, without reporting the read/parse error.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/web_imports.py:110`.

## Resolution criteria

Compare a valid manifest with no dependencies and a malformed or unreadable manifest. Verify the latter records a source diagnostic.
