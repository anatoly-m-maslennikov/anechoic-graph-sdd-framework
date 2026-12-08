---
atom_family: TKT
atom_id: AN-T-4462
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

Offline receipt checker accepted matching but incorrect Result values

## Claim

### Prose Claim

The checker accepted two equal but incorrect snapshots. The revised checker rejected the recorded counterexample.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=200769

## Resolution criteria

Verify each recorded Result against the expected values as well as its paired result.
