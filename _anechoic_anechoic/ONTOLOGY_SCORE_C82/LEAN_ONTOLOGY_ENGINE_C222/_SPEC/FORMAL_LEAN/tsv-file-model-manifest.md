## Summary

TSV Model Manifest

## Meaning

A TSV File carries tab-separated tabular data.

## Formal Manifest

```lean
def tsv_file : Node where
  ref := ⟨asset_file.ref.name ++ "//TSV"⟩
  properties := []
  authority := "SSOT"

def tsv_file_parent : ModelRelationFact :=
  ⟨tsv_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
