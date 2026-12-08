---
atom_family: TKT
atom_id: AN-T-4439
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

C117 query history did not survive the selected restart path

## Claim

### Prose Claim

A selected candidate could not reconstruct old history after restart. The pinned e292617c qualification passed C117 restart, list, fetch, SQL and controlled-expiry checks. The qualified commit is an ancestor of amm/dev.

## Evidence

- @thread:thr_5c2ngegjef#msg=113852
- @thread:thr_5c2ngegjef `4190-local-ff-e292/HANDOFF.md`

## Resolution criteria

An admitted C117 restart preserves the tested history and yields the same list, fetch and SQL evidence.
