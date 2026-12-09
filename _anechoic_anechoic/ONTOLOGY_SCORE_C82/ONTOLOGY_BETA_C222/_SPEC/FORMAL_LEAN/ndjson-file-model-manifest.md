## Summary

NDJSON Model Manifest

## Meaning

An NDJSON File carries one JSON value per line.

## Formal Manifest

```lean
def ndjson_file : Node where
  ref := ⟨asset_file.ref.name ++ "//NDJSON"⟩
  properties := []
  authority := "SSOT"

def ndjson_file_parent : ModelRelationFact :=
  ⟨ndjson_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
