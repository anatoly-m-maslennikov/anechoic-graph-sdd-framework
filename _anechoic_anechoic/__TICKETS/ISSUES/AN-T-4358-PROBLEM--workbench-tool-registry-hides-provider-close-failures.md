---
atom_family: TKT
atom_id: AN-T-4358
concern:
- subject: C43
  path: Project Structure.components
  relation: affects
container:
  component: C43
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:26:11.463423+00:00'
---

## Summary

Workbench tool registry hides provider close failures

## Claim

### Prose Claim

tool_registry_runtime.py:77-83 suppresses every close exception; ProviderBinding.close:114-117 and registry close:195-197 return normally, even when close itself is the requested operation. During invalid candidate cleanup at 106-110 it preserves the primary contract error.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/tool_registry/validation/tool_registry_runtime.py:84`.

## Resolution criteria

Fail a standalone provider close. Verify the close caller receives one explicit error.
