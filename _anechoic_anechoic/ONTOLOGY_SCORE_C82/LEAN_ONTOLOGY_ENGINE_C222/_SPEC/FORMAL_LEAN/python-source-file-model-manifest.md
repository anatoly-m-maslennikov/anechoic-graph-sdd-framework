## Summary

Python Source File Model Manifest

## Meaning

A Python Source File carries Python source code.

## Formal Manifest

```lean
def python_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//Python Source File"⟩
  properties := []
  authority := "SSOT"

def python_source_file_parent : ModelRelationFact :=
  ⟨python_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩
```
