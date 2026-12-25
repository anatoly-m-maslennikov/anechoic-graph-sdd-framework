---
atom_family: SPEC
atom_id: AN-S-5903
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

Retain ownership until matching settlement

## Claim

Release an owned reservation after matching terminal evidence of success
or confirmed failure. A confirmed native abort or pre-dispatch busy refusal
is terminal failure; a possibly dispatched transaction with no matching
settlement remains unknown. Keep ownership when settlement is missing, foreign,
or unknown.

## Formal Claim

```lean
import BehaviorTraits.deliver_every_failure_to_the_caller

namespace FormalSpec.Api

def owner_can_release (observed : Option Settlement) : Bool :=
  observed == some .succeeded || observed == some .failed

theorem owner_can_release_iff (observed : Option Settlement) :
    owner_can_release observed = true ↔ observed = some .succeeded ∨ observed = some .failed := by
  simp [owner_can_release]

end FormalSpec.Api
```
