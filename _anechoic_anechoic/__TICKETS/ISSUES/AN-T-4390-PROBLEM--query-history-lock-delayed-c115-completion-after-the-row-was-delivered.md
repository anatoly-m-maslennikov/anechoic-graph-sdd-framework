---
atom_family: TKT
atom_id: AN-T-4390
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

Query-history lock delayed C115 completion after the row was delivered

## Claim

### Prose Claim

On the pinned 61b26d268a candidate, the row reached the caller immediately, but the completion frame waited 1.007 seconds for a held query-history lock. This is a tested dependency rather than a normal latency estimate.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=262781
- @thread:thr_ubfg8ww4bq#msg=262805

## Resolution criteria

Hold the QueryLog write lock while running an ordinary query. Verify the terminal frame follows the query without waiting for history persistence.
