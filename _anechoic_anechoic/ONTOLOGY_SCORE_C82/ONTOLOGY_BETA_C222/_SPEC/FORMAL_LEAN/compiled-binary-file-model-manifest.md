## Summary

Compiled Binary File Model Manifest

## Meaning

A Compiled Binary File carries compiled code for execution, loading, or linking. A Rust build can produce this type.

## Formal Manifest

```lean
def compiled_binary_file : Node where
  ref := ⟨executable_file.ref.name ++ "//Compiled Binary File"⟩
  properties := []
  authority := "SSOT"

def compiled_binary_file_parent : ModelRelationFact :=
  ⟨compiled_binary_file.ref.name, is_narrower_than, executable_file.ref.name⟩
```
