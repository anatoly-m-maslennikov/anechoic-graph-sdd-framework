---
atom_family: TKT
atom_id: AN-T-4346
concern:
- subject: C96
  path: Project Structure.components
  relation: affects
container:
  component: C96
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Bytecode lint silently skips malformed shell launch commands

## Claim

### Prose Claim

_python_launch_sources.py:117-123 returns False on shlex ValueError; shell_findings:137-150 records only True, so malformed shell input is reported as no violation to bytecode.py:47,64 callers.

Source `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks/_python_launch_sources.py:123`.

## Resolution criteria

Supply a shell launch command with malformed quoting. Verify the check reports its path and parse failure.
