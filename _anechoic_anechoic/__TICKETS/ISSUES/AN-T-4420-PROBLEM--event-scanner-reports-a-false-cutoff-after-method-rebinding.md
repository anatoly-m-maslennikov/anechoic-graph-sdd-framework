---
atom_family: TKT
atom_id: AN-T-4420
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

Event scanner reports a false cutoff after method rebinding

## Claim

### Prose Claim

The scanner treats a rebound same-class method as its declared method and reports a false Event.wait cutoff; the focused reproduction confirms the finding.

## Evidence

- @thread:thr_778pk3xp8b#msg=23152

## Resolution criteria

Fix the isolated detector before adoption. A rebound same-class method can change Event.wait and must produce an unresolved result.
