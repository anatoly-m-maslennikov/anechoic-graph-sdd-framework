## Summary

Realization Model Manifest

## Meaning

A Realization describes the implemented system.

## Formal Manifest

```lean
def realization : Node where
  ref := ⟨ssot_artifact.ref.name ++ "//Realization"⟩
  properties := []
  authority := "SSOT"

def realization_parent : ModelRelationFact :=
  ⟨realization.ref.name, is_narrower_than, ssot_artifact.ref.name⟩
```
