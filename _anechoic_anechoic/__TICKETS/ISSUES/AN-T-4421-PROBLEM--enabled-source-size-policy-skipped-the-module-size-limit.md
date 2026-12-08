---
atom_family: TKT
atom_id: AN-T-4421
container:
  component: C96
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C96
  path: Project Structure.components
  relation: affects
---

## Summary

Enabled source-size policy skipped the module size limit

## Claim

### Prose Claim

A read-only audit found source-size checking enabled but CHECK_MODULE_SIZE false, contrary to the 6 KiB module policy.

## Evidence

- @thread:thr_5je2jn33zw#msg=671515
- @thread:thr_5je2jn33zw#msg=671640

## Resolution criteria

Historical code and policy audit; no current state verified. The requested per-check severity was a new capability, not itself proof of a defect.
