---
atom_family: TKT
atom_id: AN-T-4363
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

MCP Docker startup omits unknown effects after a failed launch

## Claim

### Prose Claim

docker/shared_mcp_launcher.py:84-95 suppresses all subprocess exceptions; :116-136 maps them to docker_start_failed with no return code. A timeout or transport failure can leave Docker start effects unknown, but response reports failure without that uncertainty.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/shared_mcp_launcher.py:95`.

## Resolution criteria

Inject a launch timeout after submission. Verify the failed response states that the launch effect is unknown.
