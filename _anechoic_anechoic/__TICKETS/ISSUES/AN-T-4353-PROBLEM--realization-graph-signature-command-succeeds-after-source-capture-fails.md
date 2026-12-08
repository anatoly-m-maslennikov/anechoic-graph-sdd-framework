---
atom_family: TKT
atom_id: AN-T-4353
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

Realization Graph signature command succeeds after source capture fails

## Claim

### Prose Claim

graph_inputs.py:267-313 converts source, checksum, subprocess and other errors to None. realization_graph.py:169-179 and :212-219 serialize signature null and return exit code 0, without the cause.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION/graph_inputs.py:313`.

## Resolution criteria

Inject a source-read or signature subprocess error. Verify the command reports that error with a nonzero status.
