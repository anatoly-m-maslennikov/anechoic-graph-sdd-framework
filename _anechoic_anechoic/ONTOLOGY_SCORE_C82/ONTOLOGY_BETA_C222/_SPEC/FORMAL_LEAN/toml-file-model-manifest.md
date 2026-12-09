## Summary

TOML Model Manifest

## Meaning

A TOML File carries TOML content.

## Formal Manifest

```lean
def toml_file : Node where
  ref := ⟨non_executable_file.ref.name ++ "//TOML"⟩
  properties := []
  authority := "SSOT"

def toml_file_parent : ModelRelationFact :=
  ⟨toml_file.ref.name, is_narrower_than, non_executable_file.ref.name⟩
```
