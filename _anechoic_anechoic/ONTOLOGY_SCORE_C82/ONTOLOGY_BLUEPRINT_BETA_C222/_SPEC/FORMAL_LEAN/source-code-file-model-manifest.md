## Summary

Source Code File Model Manifest

## Meaning

A Source Code File carries code for an interpreter or compiler. Rust source uses this type.

## Formal Manifest

```lean
def source_code_file : Node where
  ref := ⟨executable_file.ref.name ++ "//Source Code File"⟩
  properties := []
  authority := "SSOT"

def source_code_file_parent : ModelRelationFact :=
  ⟨source_code_file.ref.name, is_narrower_than, executable_file.ref.name⟩
```
