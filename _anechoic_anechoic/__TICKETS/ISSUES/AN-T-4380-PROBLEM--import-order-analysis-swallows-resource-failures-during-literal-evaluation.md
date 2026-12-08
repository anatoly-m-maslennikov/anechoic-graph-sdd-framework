---
atom_family: TKT
atom_id: AN-T-4380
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

Import order analysis swallows resource failures during literal evaluation

## Claim

### Prose Claim

_binding treats ast.literal_eval MemoryError or RecursionError like an ordinary nonliteral and returns None (python_import_order.py:27-50); traversal continues with conservative evidence and no diagnostic for resource failure.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/analysis/python_import_order.py:35`.

## Resolution criteria

Inject MemoryError or RecursionError during literal evaluation. Verify analysis reports the failure separately from an ordinary nonliteral expression.
