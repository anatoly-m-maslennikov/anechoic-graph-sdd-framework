---
atom_family: TKT
atom_id: AN-T-4474
container:
  component: C75
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C75
  path: Project Structure.components
  relation: affects
---

## Summary

Fixed seed contradicted fresh-random request

## Claim

### Prose Claim

Generator initially defaulted to a fixed seed; user corrected it.

## Evidence

- @thread:thr_2d6vbk8kxn#msg=79560
- @thread:thr_2d6vbk8kxn#msg=79566
- @thread:thr_2d6vbk8kxn#msg=79648

## Resolution criteria

Two subsequent default runs produced different cases and each passed 1,032 scored cases; seeds remained available for replay.
