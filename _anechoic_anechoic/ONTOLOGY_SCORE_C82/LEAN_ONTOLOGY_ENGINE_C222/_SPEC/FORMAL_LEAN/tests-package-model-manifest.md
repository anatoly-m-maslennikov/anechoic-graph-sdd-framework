## Summary

Tests Package Model Manifest

## Meaning

The `__tests` folder suffix marks a Tests Package and its descendants.

## Formal Manifest

```lean
def tests_package : Node where
  ref := ⟨package.ref.name ++ "//Tests Package"⟩
  properties := []
  authority := "SSOT"

def tests_package_parent : ModelRelationFact :=
  ⟨tests_package.ref.name, is_narrower_than, package.ref.name⟩
```
