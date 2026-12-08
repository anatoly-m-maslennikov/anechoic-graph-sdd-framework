---
atom_family: TKT
atom_id: AN-T-4472
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C14
  path: Project Structure.components
  relation: affects
---

## Summary

MVP Spec added an unrequested single-database restriction

## Claim

### Prose Claim

The Operator allowed access across the Project databases. The assistant added a single-database restriction to the MVP rules. The Operator corrected it, and the next Spec update removed that restriction.

## Evidence

- @thread:thr_2d6vbk8kxn#msg=57548
- @thread:thr_2d6vbk8kxn#msg=57554
- @thread:thr_2d6vbk8kxn#msg=57635

## Resolution criteria

The MVP Spec states the requested access model and does not add a database-count restriction without approval.
