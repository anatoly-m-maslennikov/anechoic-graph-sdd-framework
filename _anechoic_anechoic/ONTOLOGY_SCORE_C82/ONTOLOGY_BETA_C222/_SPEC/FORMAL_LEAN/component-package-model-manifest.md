## Summary

Component Package Model Manifest

## Meaning

A Component Package realizes a Component.

## Formal Manifest

```lean
def component_package : Node where
  ref := ⟨implementation_package.ref.name ++ "//Component Package"⟩
  properties := []
  authority := "SSOT"

def component_package_parent : ModelRelationFact :=
  ⟨component_package.ref.name, is_narrower_than, implementation_package.ref.name⟩
```
