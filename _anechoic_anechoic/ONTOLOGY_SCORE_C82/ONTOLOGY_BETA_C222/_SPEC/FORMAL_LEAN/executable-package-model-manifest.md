## Summary

Executable Package Model Manifest

## Meaning

An Executable Package contains executable code.

## Formal Manifest

```lean
def executable_package : Node where
  ref := ⟨package.ref.name ++ "//Executable Package"⟩
  properties := []
  authority := "SSOT"

def executable_package_parent : ModelRelationFact :=
  ⟨executable_package.ref.name, is_narrower_than, package.ref.name⟩
```
