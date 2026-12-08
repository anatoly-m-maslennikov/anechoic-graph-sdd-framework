## Summary

Component Package Model Manifest

## Meaning

A Component Package groups implementation code owned by a Component.

## Formal Manifest

```lean
def component_package : Node where
  ref := ⟨programmatic_package.ref.name ++ "//Component Package"⟩
  properties := []
  authority := "SSOT"

def component_package_parent : ModelRelationFact :=
  ⟨component_package.ref.name, is_narrower_than, programmatic_package.ref.name⟩
```
