---
atom_family: TKT
atom_id: AN-T-4362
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
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Workbench bridge launcher treats unreadable state as absent

## Claim

### Prose Claim

start_workbench_codex.py:33-38 conflates missing state with permission, I/O and JSON errors; main:143-161 treats that as no owned bridge and starts another process, despite unknown existing state. Readiness polling:119-132 eventually reports a generic timeout.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_CODEX/start_workbench_codex.py:37`.

## Resolution criteria

Inject a failure reading existing bridge state. Verify the launcher reports the failure before starting another bridge.
