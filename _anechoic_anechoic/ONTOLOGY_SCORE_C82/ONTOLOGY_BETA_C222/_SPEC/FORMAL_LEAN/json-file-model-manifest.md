## Summary

JSON Model Manifest

## Meaning

A JSON File carries a JSON document.

## Formal Manifest

```lean
def json_file : Node where
  ref := ⟨asset_file.ref.name ++ "//JSON"⟩
  properties := []
  authority := "SSOT"

def json_file_parent : ModelRelationFact :=
  ⟨json_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
