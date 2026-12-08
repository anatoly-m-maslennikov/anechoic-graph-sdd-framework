## Summary

Tests Module Model Manifest

## Meaning

A Tests Module carries executable code inside a Tests Package.

## Formal Manifest

```lean
def tests_module : Node where
  ref := ⟨module_node.ref.name ++ "//Tests Module"⟩
  properties := []
  authority := "SSOT"

def tests_module_parent : ModelRelationFact :=
  ⟨tests_module.ref.name, is_narrower_than, module_node.ref.name⟩
```
