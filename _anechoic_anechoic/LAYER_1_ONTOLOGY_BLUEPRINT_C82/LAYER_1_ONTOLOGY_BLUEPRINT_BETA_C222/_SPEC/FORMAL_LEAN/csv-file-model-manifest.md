## Summary

CSV Model Manifest

## Meaning

A CSV File carries comma-separated tabular data.

## Formal Manifest

```lean
def csv_file : Node where
  ref := ⟨asset_file.ref.name ++ "//CSV"⟩
  properties := []
  authority := "SSOT"

def csv_file_parent : ModelRelationFact :=
  ⟨csv_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
