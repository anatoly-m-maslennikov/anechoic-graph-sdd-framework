## Summary

YAML Model Manifest

## Meaning

A YAML File carries YAML content.

## Formal Manifest

```lean
def yaml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//YAML"⟩
  properties := []
  authority := "SSOT"

def yaml_file_parent : ModelRelationFact :=
  ⟨yaml_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
