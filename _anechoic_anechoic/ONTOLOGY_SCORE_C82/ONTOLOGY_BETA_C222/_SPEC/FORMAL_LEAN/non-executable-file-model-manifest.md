## Summary

Non-executable File Model Manifest

## Meaning

A Non-executable File carries content that is not executable code.

## Formal Manifest

```lean
def non_executable_file : Node where
  ref := ⟨file_parent.source ++ "//Non-executable File"⟩
  properties := []
  authority := "SSOT"

def non_executable_file_parent : ModelRelationFact :=
  ⟨non_executable_file.ref.name, is_narrower_than, file_parent.source⟩
```
