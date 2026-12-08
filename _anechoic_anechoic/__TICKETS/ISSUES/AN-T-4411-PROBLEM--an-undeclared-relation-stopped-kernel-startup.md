---
atom_family: TKT
atom_id: AN-T-4411
container:
  component: C59
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C59
  path: Project Structure.components
  relation: affects
---

## Summary

An undeclared Relation stopped Kernel startup

## Claim

### Prose Claim

An unrecognized SERVES relation stopped dev-local startup; a later real-Project canary exited on IS_REFERENCE.

## Evidence

- @thread:thr_5je2jn33zw#msg=433165
- @thread:thr_5je2jn33zw#msg=433319
- @thread:thr_5je2jn33zw#msg=631633
- @thread:thr_5je2jn33zw#msg=631894
- @thread:thr_5je2jn33zw#msg=632095
- @thread:thr_5je2jn33zw#msg=632370

## Resolution criteria

Run startup against a carrier with an undeclared Relation. Verify a queryable ingestion error and Project query availability through Workbench or MCP.
