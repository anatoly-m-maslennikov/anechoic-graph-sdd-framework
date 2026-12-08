## Summary

Implementation Package Model Manifest

## Meaning

An Implementation Package groups implementation code.

## Formal Manifest

```lean
def implementation_package : Node where
  ref := ⟨executable_package.ref.name ++ "//Implementation Package"⟩
  properties := []
  authority := "SSOT"

def implementation_package_parent : ModelRelationFact :=
  ⟨implementation_package.ref.name, is_narrower_than, executable_package.ref.name⟩
```
