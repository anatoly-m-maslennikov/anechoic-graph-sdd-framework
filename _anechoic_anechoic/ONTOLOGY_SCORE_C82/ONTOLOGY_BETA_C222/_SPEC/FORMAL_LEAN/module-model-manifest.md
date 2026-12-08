## Summary

Module Model Manifest

## Meaning

A Module is one implementation source file.

## Formal Manifest

```lean
def module_node : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Module"⟩
  properties := ["Language"]
  authority := "SSOT"

def module_parent : ModelRelationFact :=
  ⟨module_node.ref.name, is_contained_by, content_artifacts.ref.name⟩
```
