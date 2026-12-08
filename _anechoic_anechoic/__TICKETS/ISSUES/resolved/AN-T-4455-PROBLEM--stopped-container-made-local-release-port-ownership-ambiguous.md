---
atom_family: TKT
atom_id: AN-T-4455
container:
  component: C63
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C63
  path: Project Structure.components
  relation: affects
---

## Summary

Stopped container made Local Release port ownership ambiguous

## Claim

### Prose Claim

A stopped container prevented cutover from identifying the live container serving the target port. The follow-up changed the selection to the running container for the requested Project.

## Evidence

- @thread:thr_5je2jn33zw#msg=653188
- @thread:thr_5je2jn33zw#msg=653480

## Resolution criteria

With a matching running owner and a stale stopped container, qualify and replace only the verified live owner.
