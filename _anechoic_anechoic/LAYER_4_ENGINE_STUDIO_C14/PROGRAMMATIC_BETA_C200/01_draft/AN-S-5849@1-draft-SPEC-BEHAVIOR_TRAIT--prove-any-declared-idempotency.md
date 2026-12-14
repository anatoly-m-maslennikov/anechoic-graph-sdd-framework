---
atom_family: SPEC
atom_id: AN-S-5849
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.387432+00:00'
---

## Summary

Prove any declared idempotency

## Purpose

An Endpoint that claims idempotency declares equivalent requests and the
observed state. Prove that an equivalent later request preserves that state
after the first request. The claim gives no permission to replay or retry
automatically.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

-- An opt-in claim names the operation and the part of state being compared.
structure Idempotency (Input : Type) where
  State : Type
  Observed : Type
  equivalent_requests : Input → Input → Prop
  same_request : ∀ input, equivalent_requests input input
  observe : State → Observed
  apply_request : State → Input → State
  repeat_preserves_state : ∀ initial first later,
    equivalent_requests first later →
    observe (apply_request (apply_request initial first) later) =
      observe (apply_request initial first)

def Idempotency.guarantee (claim : Idempotency Input) : Guarantee Input :=
  ⟨Idempotency, claim⟩

end FormalSpec
```
