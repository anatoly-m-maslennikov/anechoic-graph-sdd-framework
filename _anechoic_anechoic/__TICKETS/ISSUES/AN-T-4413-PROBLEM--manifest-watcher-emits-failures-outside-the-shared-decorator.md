---
atom_family: TKT
atom_id: AN-T-4413
container:
  component: C62
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C62
  path: Project Structure.components
  relation: affects
---

## Summary

Manifest watcher emits failures outside the shared decorator

## Claim

### Prose Claim

Registered background handler emits locally in its exception path. The bounded error-boundary audit confirmed the listed site.

## Evidence

- @thread:thr_86zjijbcaj#msg=433955 `logging-boundaries/confirmed.json`
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/MANIFEST_RUNTIME_C62/runtime.py:150`

## Resolution criteria

Inject a failure at the listed entry point and verify one structured diagnostic through the shared boundary.
