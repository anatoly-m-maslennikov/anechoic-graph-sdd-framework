---
atom_family: TKT
atom_id: AN-T-4392
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C14
  path: Project Structure.components
  relation: affects
---

## Summary

Selected host test fails under the recorded import mode

## Claim

### Prose Claim

The test uses a relative import without a known package in the recorded pytest import mode.

## Evidence

- @thread:thr_s7mk2nxt95 `rust-inventory/issue-migration/selected-drift-e29261.TFG3fi/committed-test-import-mode.log:25`
- @thread:thr_s7mk2nxt95 `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query/test_project_tool_session.py:200`

## Resolution criteria

Use the supported pytest import mode for the Selected host test and verify that the fixture import succeeds.
