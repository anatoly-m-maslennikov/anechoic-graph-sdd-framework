---
atom_family: TKT
atom_id: AN-T-4414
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

Failed Local Release startup probes were unavailable after cleanup

## Claim

### Prose Claim

AN-T-4200 failed at start_mcp. Cleanup left the exact failed probe unavailable, so diagnosis could not identify the cause. Later focused diagnostic work did not establish completion of packaged qualification.

## Evidence

- @thread:thr_igdr3vibi6#msg=196
- `.anechoic_runtime/simple_local_release/reports/failures/an-t-4200-poll-recovery.md`

## Resolution criteria

Fail the packaged startup probe and verify Local Release keeps the failed probe identity, exit result and available diagnostic output after cleanup.
