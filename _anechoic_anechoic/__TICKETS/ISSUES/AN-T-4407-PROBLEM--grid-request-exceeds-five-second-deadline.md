---
atom_family: TKT
atom_id: AN-T-4407
container:
  component: C46
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C46
  path: Project Structure.components
  relation: affects
---

## Summary

Grid request exceeds five-second deadline

## Claim

### Prose Claim

Real source rebuild reproduced the timeout on exact base and candidate. Status stayed responsive; the trace did not identify the holder. The full host replay also passed.

## Evidence

- @thread:thr_suxvq55fvb#msg=2532

## Resolution criteria

Replay the exact rebuilt view on base and repaired candidate. Verify it returns within its declared budget and retain the lease or process trace on timeout.
