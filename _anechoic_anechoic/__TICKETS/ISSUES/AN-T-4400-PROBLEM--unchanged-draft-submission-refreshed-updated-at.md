---
atom_family: TKT
atom_id: AN-T-4400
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

Unchanged Draft submission refreshed Updated At

## Claim

### Prose Claim

An in-memory check reported that identical body submission and empty relation removal refreshed Updated At despite Active rules requiring unchanged Draft metadata.

## Evidence

- @thread:thr_5je2jn33zw#msg=532426
- @thread:thr_5je2jn33zw#msg=533309

## Resolution criteria

Submit the identical Draft body and remove zero Relations. Verify the returned revision and Updated At remain unchanged.
