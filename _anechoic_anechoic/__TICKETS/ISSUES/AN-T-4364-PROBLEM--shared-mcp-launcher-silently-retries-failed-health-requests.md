---
atom_family: TKT
atom_id: AN-T-4364
concern:
- subject: C21
  path: Project Structure.components
  relation: affects
container:
  component: C21
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Shared MCP launcher silently retries failed health requests

## Claim

### Prose Claim

shared_mcp_launch_support.py:237-250 converts every health probe exception to None; shared_mcp_launcher.py:156-179 sleeps and probes again until ready or degraded, with no error for the failed probe and no timeout visible in that loop.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/shared_support/shared_mcp_launch_support.py:250`.

## Resolution criteria

Inject a transport failure during a health request. Verify the invocation reports it and does not replay that failed attempt.
