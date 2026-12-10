## Summary

Package Model Manifest

## Meaning

A Package groups implementation or asset files in a folder.

## Formal Manifest

```lean
def package : Node where
  ref := ⟨realization_structure.ref.name ++ "/Package"⟩
  properties := []
  authority := "SSOT"

def package_parent : ModelRelationFact :=
  ⟨package.ref.name, is_contained_by, realization_structure.ref.name⟩
```
