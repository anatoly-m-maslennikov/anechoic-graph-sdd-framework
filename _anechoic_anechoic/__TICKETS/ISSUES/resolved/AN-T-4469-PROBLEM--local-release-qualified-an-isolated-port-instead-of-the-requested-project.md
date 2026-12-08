---
atom_family: TKT
atom_id: AN-T-4469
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

Local Release qualified an isolated port instead of the requested Project

## Claim

### Prose Claim

A release run launched from an isolated checkout was reported complete while the intended Project port 7777 still served the old build. The follow-up identified the unselected Project target and qualified the intended port.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=42291
- @thread:thr_ubfg8ww4bq#msg=42305
- @thread:thr_ubfg8ww4bq#msg=42404

## Resolution criteria

Verify the Local Release receipt names the requested Project and port 7777, and check that port reports the newly qualified image.
