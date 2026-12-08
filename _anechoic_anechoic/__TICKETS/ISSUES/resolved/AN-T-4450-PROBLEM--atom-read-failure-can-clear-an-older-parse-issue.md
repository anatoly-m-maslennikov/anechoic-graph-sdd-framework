---
atom_family: TKT
atom_id: AN-T-4450
container:
  component: C59
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C59
  path: Project Structure.components
  relation: affects
---

## Summary

Atom read failure can clear an older parse issue

## Claim

### Prose Claim

An Atom read failure can clear an older parse issue for the same path; a regression and fix are required before sealing.

## Evidence

- @thread:thr_mbmyvgsbqh#msg=1548
- @thread:thr_mbmyvgsbqh#msg=1747

## Resolution criteria

The sealed replay preserved a prior parse issue during a read failure and allowed clearing after a successful recheck or confirmed removal.
