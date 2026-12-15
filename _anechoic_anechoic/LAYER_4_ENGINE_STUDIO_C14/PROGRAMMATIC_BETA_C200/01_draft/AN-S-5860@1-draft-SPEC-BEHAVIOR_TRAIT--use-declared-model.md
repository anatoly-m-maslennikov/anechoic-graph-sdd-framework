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

For each rule or value owned by the Model, resolve it from the admitted
Model or a generated artifact bound to that Model revision. Reject an
independently maintained copy, even when its value matches. Report a typed
error when a required declaration cannot be resolved.

Check implementation dependencies against the governing declarations.
Vary or remove a declaration in a fixture while keeping implementation
source fixed. The implementation must use the changed value or report
the required error. The Solution owns generic parsing, compilation, and
evaluation.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

def uses_declared_model {Model Key Value : Type}
    (declared effective : Model → Key → Option Value) : Prop :=
  ∀ model key, effective model key = declared model key

end FormalSpec
```
