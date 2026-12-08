---
atom_family: TKT
atom_id: AN-T-4341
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
  updated_at: '2026-12-08T13:07:15.151319+00:00'
---

## Summary

Import order analysis skips Python compile errors

## Claim

### Prose Claim

The Python import order analyzer skips source files when compile raises. A top-level return passes AST parsing, fails compilation, and yields an empty finding list without a diagnostic.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/analysis/python_import_order.py:60`.

## Resolution criteria

Run import order analysis on a source file with a top-level return. Verify a diagnostic names the file and compilation error.
