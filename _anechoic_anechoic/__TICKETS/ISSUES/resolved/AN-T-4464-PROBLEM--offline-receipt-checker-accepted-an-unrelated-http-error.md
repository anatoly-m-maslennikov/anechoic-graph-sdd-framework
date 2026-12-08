---
atom_family: TKT
atom_id: AN-T-4464
container:
  component: C96
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C96
  path: Project Structure.components
  relation: affects
---

## Summary

Offline receipt checker accepted an unrelated HTTP error

## Claim

### Prose Claim

A receipt with an unrelated HTTP 400 could pass the expected error gate. The revised checker rejected the recorded counterexample.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=200769

## Resolution criteria

Verify only the expected endpoint and error satisfy the check.
