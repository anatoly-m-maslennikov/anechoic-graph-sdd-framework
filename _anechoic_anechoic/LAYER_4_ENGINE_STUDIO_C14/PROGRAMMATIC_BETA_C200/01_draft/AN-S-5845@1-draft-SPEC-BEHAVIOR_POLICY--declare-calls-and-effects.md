---
atom_family: SPEC
atom_id: AN-S-5845
container:
  component: C200
tier: 2
context:
  template: behavior_policy
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:08.571931+00:00'
---

## Summary

Declare calls and effects

## Purpose

A Solution may invoke only Endpoints allowed by its Boundary and may produce
only effects declared by its Contract. Check each reachable declared branch
and bind implementation evidence to the same authority.

## Formal Policy

```lean
import Policies.DeclaredEffects

#check @FormalSpec.Graph.respects
```
