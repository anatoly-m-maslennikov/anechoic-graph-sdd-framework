---
atom_family: TKT
atom_id: AN-T-4393
container:
  component: C21
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C21
  path: Project Structure.components
  relation: affects
---

## Summary

Docker startup uses a local error handler instead of the shared decorator

## Claim

### Prose Claim

Local exception handler logs and returns exit 1 without the shared decorator. The bounded error-boundary audit confirmed the listed site.

## Evidence

- @thread:thr_86zjijbcaj#msg=433955 `logging-boundaries/confirmed.json`
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/entrypoint.py:108`

## Resolution criteria

Inject a failure at the listed entry point and verify one structured diagnostic through the shared boundary.
