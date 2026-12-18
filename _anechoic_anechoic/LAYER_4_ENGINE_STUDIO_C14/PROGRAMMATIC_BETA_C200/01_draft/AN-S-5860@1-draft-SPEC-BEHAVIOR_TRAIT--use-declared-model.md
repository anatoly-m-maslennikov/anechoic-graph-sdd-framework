---
atom_family: SPEC
atom_id: AN-S-5860
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-15T15:44:50+00:00'
---

## Summary

Use Declared Model

## Purpose

Resolve Model-owned rules from the admitted Model or an artifact bound to it.
A missing required declaration returns a typed error. Verify that changing
or removing the declaration affects behavior with implementation held fixed.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

def uses_declared_model {Model Key Value : Type}
    (declared effective : Model → Key → Option Value) : Prop :=
  ∀ model key, effective model key = declared model key

end FormalSpec
```
