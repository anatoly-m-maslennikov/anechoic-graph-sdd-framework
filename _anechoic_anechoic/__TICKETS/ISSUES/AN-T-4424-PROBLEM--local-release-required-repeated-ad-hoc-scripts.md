---
atom_family: TKT
atom_id: AN-T-4424
container:
  component: C63
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C63
  path: Project Structure.components
  relation: affects
---

## Summary

Local Release required repeated ad hoc scripts

## Claim

### Prose Claim

After asking for a supported start and continue flow, the Operator again encountered manual release steps. The follow-up recorded the packaged health check and stale port-owner repairs, but the review did not establish that all recurring manual steps were removed.

## Evidence

- @thread:thr_5je2jn33zw#msg=426931
- @thread:thr_5je2jn33zw#msg=464009
- @thread:thr_5je2jn33zw#msg=653082

## Resolution criteria

Qualify Local Release from its supported start command and resume a failed attempt with the supported continue command. Record any step that still needs a separate script.
