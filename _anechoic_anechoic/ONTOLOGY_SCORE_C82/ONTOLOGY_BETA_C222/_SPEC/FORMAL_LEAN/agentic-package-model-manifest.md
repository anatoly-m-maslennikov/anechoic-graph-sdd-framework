## Summary

Agentic Package Model Manifest

## Meaning

An Agentic Package groups assets used by agents.

## Formal Manifest

```lean
def agentic_package : Node where
  ref := ⟨asset_package.ref.name ++ "//Agentic Package"⟩
  properties := []
  authority := "SSOT"

def agentic_package_parent : ModelRelationFact :=
  ⟨agentic_package.ref.name, is_narrower_than, asset_package.ref.name⟩
```
