---
atom_family: TKT
atom_id: AN-T-4389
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

Empty deferred array metadata differs across Current and C115

## Claim

### Prose Claim

The paired public result has a metadata mismatch: Current reports has_values=false for an empty deferred array while C115 reports true; the sample is bounded.

## Evidence

- @thread:thr_qevynazsqp#msg=1195

## Resolution criteria

Replay the exact C117 paired fixture. Verify the two routes return the same has_values metadata for the empty deferred array.
