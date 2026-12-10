## Summary

Asset Package Model Manifest

## Meaning

An Asset Package groups non-executable assets.

## Formal Manifest

```lean
def asset_package : Node where
  ref := ⟨package.ref.name ++ "//Asset Package"⟩
  properties := []
  authority := "SSOT"

def asset_package_parent : ModelRelationFact :=
  ⟨asset_package.ref.name, is_narrower_than, package.ref.name⟩
```
