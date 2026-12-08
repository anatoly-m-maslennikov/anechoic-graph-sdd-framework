---
atom_family: TKT
atom_id: AN-T-4447
container:
  component: C50
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C50
  path: Project Structure.components
  relation: affects
---

## Summary

A child default could override an inherited fixed Model value

## Claim

### Prose Claim

The builder admitted child defaults that conflict with a parent fixed value. The fix preserves constraints while permitting explicitly allowed per-class values.

## Evidence

- @thread:thr_86zjijbcaj#msg=247950

## Resolution criteria

Compile a conflicting child default and verify it is refused while an explicitly admitted per-class value still works.
