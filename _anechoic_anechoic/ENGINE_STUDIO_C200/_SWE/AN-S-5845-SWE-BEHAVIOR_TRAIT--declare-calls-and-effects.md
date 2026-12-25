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
  status: active
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Declare calls and effects

## Claim

A Solution may invoke only Endpoints allowed by its Boundary and may produce
only effects declared by its Contract. Check each reachable declared branch
and bind implementation evidence to the same authority. C209 may forward only
the declared C202 edge: no-create existing opens produce no creation effect,
while creation and committed nonempty writes retain their correlated native
identity or transaction evidence.

## Formal Claim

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
