## Summary

Agentic Package Model Manifest

## Meaning

The `__agentic` folder suffix marks an Agentic Package and its descendants.

## Formal Manifest

```lean
def agentic_package : Node where
  ref := ⟨package.ref.name ++ "//Agentic Package"⟩
  properties := []
  authority := "SSOT"

def agentic_package_parent : ModelRelationFact :=
  ⟨agentic_package.ref.name, is_narrower_than, package.ref.name⟩
```
