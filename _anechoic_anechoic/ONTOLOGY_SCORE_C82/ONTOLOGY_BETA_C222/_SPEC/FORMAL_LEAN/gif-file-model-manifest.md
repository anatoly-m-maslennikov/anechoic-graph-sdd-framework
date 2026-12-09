## Summary

GIF Model Manifest

## Meaning

A GIF File carries a raster image or animation.

## Formal Manifest

```lean
def gif_file : Node where
  ref := ⟨asset_file.ref.name ++ "//GIF"⟩
  properties := []
  authority := "SSOT"

def gif_file_parent : ModelRelationFact :=
  ⟨gif_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
