## Summary

Plain Text Model Manifest

## Meaning

A Plain Text File carries text without a structured format.

## Formal Manifest

```lean
def plain_text_file : Node where
  ref := ⟨asset_file.ref.name ++ "//Plain Text"⟩
  properties := []
  authority := "SSOT"

def plain_text_file_parent : ModelRelationFact :=
  ⟨plain_text_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
