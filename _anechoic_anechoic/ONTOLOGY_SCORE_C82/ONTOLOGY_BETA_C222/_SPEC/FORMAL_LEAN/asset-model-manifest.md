## Summary

Asset Model Manifest

## Meaning

An Asset is a Module carried by a non-executable file. Location in a marked Package preserves this type.

## Formal Manifest

```lean
def asset : Node where
  ref := ⟨module_node.ref.name ++ "//Asset"⟩
  properties := []
  authority := "SSOT"

def asset_parent : ModelRelationFact :=
  ⟨asset.ref.name, is_narrower_than, module_node.ref.name⟩
```
