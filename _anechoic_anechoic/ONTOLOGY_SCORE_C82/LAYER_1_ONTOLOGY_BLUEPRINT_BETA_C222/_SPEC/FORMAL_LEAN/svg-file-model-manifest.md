## Summary

SVG Model Manifest

## Meaning

An SVG File carries vector graphics.

## Formal Manifest

```lean
def svg_file : Node where
  ref := ⟨asset_file.ref.name ++ "//SVG"⟩
  properties := []
  authority := "SSOT"

def svg_file_parent : ModelRelationFact :=
  ⟨svg_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
