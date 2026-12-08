---
atom_family: TKT
atom_id: AN-T-4449
container:
  component: C50
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C50
  path: Project Structure.components
  relation: affects
---

## Summary

Startup timing hid structured Model diagnostics

## Claim

### Prose Claim

With timing enabled, the reader could miss the structured compiler diagnostics. The fix reads the final nonblank diagnostic record.

## Evidence

- @thread:thr_86zjijbcaj#msg=247950

## Resolution criteria

Enable timings and inject a build error. Verify the structured diagnostics reach the caller.
