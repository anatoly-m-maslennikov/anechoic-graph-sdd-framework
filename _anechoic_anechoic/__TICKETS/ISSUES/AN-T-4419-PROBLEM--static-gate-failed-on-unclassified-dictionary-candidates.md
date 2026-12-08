---
atom_family: TKT
atom_id: AN-T-4419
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

Static gate failed on unclassified dictionary candidates

## Claim

### Prose Claim

The assistant made heuristic dictionary candidates block Static before classification; 49 candidates included 41 in test directories.

## Evidence

- @thread:thr_86zjijbcaj#msg=270615
- @thread:thr_86zjijbcaj#msg=270664
- @thread:thr_86zjijbcaj#msg=270688

## Resolution criteria

Separate heuristic dictionary candidates from verified violations. Prove an unclassified fixture alone cannot fail the gate.
