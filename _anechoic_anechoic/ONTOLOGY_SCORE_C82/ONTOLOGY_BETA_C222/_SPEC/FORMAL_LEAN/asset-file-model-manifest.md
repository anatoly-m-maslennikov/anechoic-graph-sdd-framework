## Summary

Asset File Model Manifest

## Meaning

An Asset File carries non-executable content. Its encoding can be text or binary data.

## Formal Manifest

```lean
def asset_file : Node where
  ref := ⟨file_parent.source ++ "//Asset File"⟩
  properties := []
  authority := "SSOT"

def asset_file_parent : ModelRelationFact :=
  ⟨asset_file.ref.name, is_narrower_than, file_parent.source⟩
```
