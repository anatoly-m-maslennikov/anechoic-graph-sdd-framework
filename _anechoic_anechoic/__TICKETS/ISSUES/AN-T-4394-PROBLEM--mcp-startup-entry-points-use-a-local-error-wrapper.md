---
atom_family: TKT
atom_id: AN-T-4394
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

MCP startup entry points use a local error wrapper

## Claim

### Prose Claim

Delegates to the MCP-local startup error wrapper. The bounded error-boundary audit confirmed the listed sites.

## Evidence

- @thread:thr_86zjijbcaj#msg=433955 `logging-boundaries/confirmed.json`
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/gateway/http_server.py:308`
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/gateway/shared_http_server.py:137`
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/host_http.py:32`
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/server.py:82`

## Resolution criteria

Inject a failure at the listed entry point and verify one structured diagnostic through the shared boundary.
