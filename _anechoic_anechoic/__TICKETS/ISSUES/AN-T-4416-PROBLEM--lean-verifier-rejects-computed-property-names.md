---
atom_family: TKT
atom_id: AN-T-4416
container:
  component: C75
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C75
  path: Project Structure.components
  relation: affects
---

## Summary

Lean verifier rejects computed Property names

## Claim

### Prose Claim

A valid string-concatenated Property name was rejected by a positive control. The reviewed thread contains a proposed fix without a matching verified completion.

## Evidence

- @thread:thr_2d6vbk8kxn#msg=73336

## Resolution criteria

Compile the computed-name fixture and verify the evaluated Property name is admitted.
