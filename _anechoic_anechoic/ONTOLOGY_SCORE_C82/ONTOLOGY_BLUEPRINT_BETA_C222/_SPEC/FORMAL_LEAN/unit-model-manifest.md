## Summary

Unit Model Manifest

## Meaning

A Unit is a class, function, or method in a Module.

## Formal Manifest

```lean
def unit : Node where
  ref := ⟨module_node.ref.name ++ "/Unit"⟩
  properties := ["Form"]
  authority := "SSOT"

def unit_parent : ModelRelationFact :=
  ⟨unit.ref.name, is_contained_by, module_node.ref.name⟩
```
