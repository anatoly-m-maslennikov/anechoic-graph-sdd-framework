---
atom_family: TKT
atom_id: AN-T-4456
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

Candidate used a shorter startup deadline than production

## Claim

### Prose Claim

A candidate exited during production startup with a fixed 150-second limit while the prior image honored 420 seconds; this was the likely cause, not proven by the receipt.

## Evidence

- @thread:thr_5je2jn33zw#msg=646716
- @thread:thr_5je2jn33zw#msg=646738
- @thread:thr_5je2jn33zw#msg=647194

## Resolution criteria

Reported follow-up removed overall startup and readiness deadlines; current deployed behavior was not independently checked.
