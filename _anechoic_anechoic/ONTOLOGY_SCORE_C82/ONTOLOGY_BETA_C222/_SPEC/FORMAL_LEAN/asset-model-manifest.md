## Summary

Asset Model Manifest

## Meaning

An Asset supplies content used by the realized system.

## Formal Manifest

```lean
def asset : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Asset"⟩
  properties := []
  authority := "SSOT"

def asset_parent : ModelRelationFact :=
  ⟨asset.ref.name, is_contained_by, content_artifacts.ref.name⟩
```
