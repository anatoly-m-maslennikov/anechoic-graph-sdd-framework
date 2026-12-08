---
atom_family: TKT
atom_id: AN-T-4401
container:
  component: C37
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C37
  path: Project Structure.components
  relation: affects
---

## Summary

Entity Graph renderer reports one failure twice

## Claim

### Prose Claim

The callback prints the rendering failure and returns exit 1. The outer decorator wrapper also reports the nonzero exit. The bounded error-boundary audit confirmed the listed site.

## Evidence

- @thread:thr_86zjijbcaj#msg=433955 `logging-boundaries/confirmed.json`
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/render_entity_tree.py:259`

## Resolution criteria

Inject a failure at the listed entry point and verify one structured diagnostic through the shared boundary.
