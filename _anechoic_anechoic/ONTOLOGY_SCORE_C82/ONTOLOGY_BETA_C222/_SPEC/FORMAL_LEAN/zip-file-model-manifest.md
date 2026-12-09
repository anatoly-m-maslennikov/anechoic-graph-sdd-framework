## Summary

ZIP Model Manifest

## Meaning

A ZIP File carries a ZIP archive.

## Formal Manifest

```lean
def zip_file : Node where
  ref := ⟨asset_file.ref.name ++ "//ZIP"⟩
  properties := []
  authority := "SSOT"

def zip_file_parent : ModelRelationFact :=
  ⟨zip_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
