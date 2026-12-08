---
atom_family: TKT
atom_id: AN-T-4386
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C14
  path: Project Structure.components
  relation: affects
---

## Summary

C115 Darwin startup failed before dispatch on a QueryLog lock conflict

## Claim

### Prose Claim

The pinned Darwin build exited before dispatch in the observed lock-conflict case. A separate lease-file control passed. The current route still needs an equivalent startup regression run.

## Evidence

- @thread:thr_s7mk2nxt95#msg=17608 `rust-inventory/issue-migration/c115-darwin-querylog-lock-e29261.json`

## Resolution criteria

Run the exact startup test on the admitted Darwin binary and verify lock ownership, successful socket admission or an explicit startup error.
