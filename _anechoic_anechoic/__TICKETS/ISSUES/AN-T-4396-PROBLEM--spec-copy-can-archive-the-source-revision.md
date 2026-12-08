---
atom_family: TKT
atom_id: AN-T-4396
container:
  component: C35
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C35
  path: Project Structure.components
  relation: affects
---

## Summary

Spec copy can archive the source revision

## Claim

### Prose Claim

A production check reported that publishing an existing SPEC as a copy archived the source. The review did not establish current behavior of that exact route.

## Evidence

- @thread:thr_7yqbh46scx#msg=74558
- @thread:thr_7yqbh46scx#msg=74604

## Resolution criteria

Publish a copy of an Active Spec on an isolated Project. Verify the copy is created with its own identity and the source remains Active.
