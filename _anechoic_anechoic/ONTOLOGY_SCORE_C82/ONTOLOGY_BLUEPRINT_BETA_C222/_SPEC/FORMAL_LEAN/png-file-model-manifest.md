## Summary

PNG Model Manifest

## Meaning

A PNG File carries a raster image.

## Formal Manifest

```lean
def png_file : Node where
  ref := ⟨asset_file.ref.name ++ "//PNG"⟩
  properties := []
  authority := "SSOT"

def png_file_parent : ModelRelationFact :=
  ⟨png_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
