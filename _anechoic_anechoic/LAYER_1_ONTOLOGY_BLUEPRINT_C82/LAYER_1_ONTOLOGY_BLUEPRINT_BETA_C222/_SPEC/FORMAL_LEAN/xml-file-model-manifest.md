## Summary

XML Model Manifest

## Meaning

An XML File carries XML data.

## Formal Manifest

```lean
def xml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//XML"⟩
  properties := []
  authority := "SSOT"

def xml_file_parent : ModelRelationFact :=
  ⟨xml_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
