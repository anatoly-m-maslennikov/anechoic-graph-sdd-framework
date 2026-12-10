## Summary

Programmatic Module Model Manifest

## Meaning

A Programmatic Module carries executable code in an ordinary Package.

## Formal Manifest

```lean
def programmatic_module : Node where
  ref := ⟨module_node.ref.name ++ "//Programmatic Module"⟩
  properties := []
  authority := "SSOT"

def programmatic_module_parent : ModelRelationFact :=
  ⟨programmatic_module.ref.name, is_narrower_than, module_node.ref.name⟩
```
