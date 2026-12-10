## Summary

JPEG Model Manifest

## Meaning

A JPEG File carries a raster image.

## Formal Manifest

```lean
def jpeg_file : Node where
  ref := ⟨asset_file.ref.name ++ "//JPEG"⟩
  properties := []
  authority := "SSOT"

def jpeg_file_parent : ModelRelationFact :=
  ⟨jpeg_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
