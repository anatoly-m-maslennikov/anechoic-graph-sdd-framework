---
atom_family: SPEC
atom_id: AN-S-5845
container:
  component: C200
tier: 2
context:
  template: behavior_trait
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

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

def Graph.respects (permits_call : {output : Type} → Endpoint output → Prop)
    (permits_effect : Effect → Prop) : Graph Endpoint Effect → Prop
  | .finish effects => ∀ effect ∈ effects, permits_effect effect
  | .call endpoint next => permits_call endpoint ∧ ∀ output,
      (next output).respects permits_call permits_effect

end FormalSpec
```
