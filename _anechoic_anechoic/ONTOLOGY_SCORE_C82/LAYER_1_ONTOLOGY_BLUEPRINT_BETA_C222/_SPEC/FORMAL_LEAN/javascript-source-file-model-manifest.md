## Summary

JavaScript Source File Model Manifest

## Meaning

A JavaScript Source File carries JavaScript source code.

## Formal Manifest

```lean
def javascript_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//JavaScript Source File"⟩
  properties := []
  authority := "SSOT"

def javascript_source_file_parent : ModelRelationFact :=
  ⟨javascript_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩
```
