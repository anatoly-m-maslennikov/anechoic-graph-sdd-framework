## Summary

Asset Model Manifest

## Meaning

Asset is the default Module type for a non-executable file.

## Formal Manifest

```lean
def asset : Node where
  ref := ⟨module_node.ref.name ++ "//Asset"⟩
  properties := []
  authority := "SSOT"

def asset_parent : ModelRelationFact :=
  ⟨asset.ref.name, is_narrower_than, module_node.ref.name⟩
```
