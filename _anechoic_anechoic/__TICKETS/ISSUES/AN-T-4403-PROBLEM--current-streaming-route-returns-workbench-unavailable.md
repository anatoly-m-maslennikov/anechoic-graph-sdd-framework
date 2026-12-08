---
atom_family: TKT
atom_id: AN-T-4403
container:
  component: C43
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C43
  path: Project Structure.components
  relation: affects
---

## Summary

Current streaming route returns workbench_unavailable

## Claim

### Prose Claim

C45 attaches a streaming router only for C115; the Current owner method returns workbench_unavailable before SQL dispatch, leaving C117 parity broken.

## Evidence

- @thread:thr_s7mk2nxt95#msg=5945

## Resolution criteria

The recorded 86c65c19 route refused Current before SQL dispatch while Selected returned all 4096 rows. The Operator later deferred streaming; retain the observed regression as evidence for any future adoption.

The Operator deferred this route. Keep the observed evidence for a future adoption decision.
