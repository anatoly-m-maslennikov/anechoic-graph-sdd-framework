---
atom_family: TKT
atom_id: AN-T-4467
container:
  component: C43
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C43
  path: Project Structure.components
  relation: affects
---

## Summary

A qualification receipt cited the wrong concurrent Workbench test

## Claim

### Prose Claim

The qualification receipt named the wrong selector. The retained erratum corrects the selector and records a passing run of the intended concurrent Workbench regression.

## Evidence

- @thread:thr_5c2ngegjef#msg=86338
- @thread:thr_5c2ngegjef `4190-query-regression-r01/ERRATUM.md`

## Resolution criteria

Keep the executed test selector and exact build in the receipt and verify the referenced test ran.
