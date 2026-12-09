## Summary

PDF Model Manifest

## Meaning

A PDF File carries a Portable Document Format document.

## Formal Manifest

```lean
def pdf_file : Node where
  ref := ⟨asset_file.ref.name ++ "//PDF"⟩
  properties := []
  authority := "SSOT"

def pdf_file_parent : ModelRelationFact :=
  ⟨pdf_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
