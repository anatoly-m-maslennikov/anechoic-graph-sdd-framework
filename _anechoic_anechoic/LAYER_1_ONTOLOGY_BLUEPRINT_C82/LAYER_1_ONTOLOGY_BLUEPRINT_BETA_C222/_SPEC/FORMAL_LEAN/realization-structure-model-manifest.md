## Summary

Structure Model Manifest

## Meaning

Realization Structure groups Packages.

## Formal Manifest

```lean
def realization_structure : Node where
  ref := ⟨realization.ref.name ++ "/Structure"⟩
  properties := []
  authority := "SSOT"

def realization_structure_parent : ModelRelationFact :=
  ⟨realization_structure.ref.name, is_contained_by, realization.ref.name⟩
```
