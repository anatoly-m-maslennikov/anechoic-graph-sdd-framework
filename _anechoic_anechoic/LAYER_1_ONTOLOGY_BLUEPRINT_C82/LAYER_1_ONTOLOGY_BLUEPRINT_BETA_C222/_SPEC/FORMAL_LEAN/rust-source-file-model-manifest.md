## Summary

Rust Source File Model Manifest

## Meaning

A Rust Source File carries Rust source code.

## Formal Manifest

```lean
def rust_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//Rust Source File"⟩
  properties := []
  authority := "SSOT"

def rust_source_file_parent : ModelRelationFact :=
  ⟨rust_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩
```
