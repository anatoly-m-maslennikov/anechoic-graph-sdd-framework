## Summary

Programmatic Package Model Manifest

## Meaning

An unmarked Package with at least one executable file is a Programmatic Package.

## Formal Manifest

```lean
def programmatic_package : Node where
  ref := ⟨package.ref.name ++ "//Programmatic Package"⟩
  properties := []
  authority := "SSOT"

def programmatic_package_parent : ModelRelationFact :=
  ⟨programmatic_package.ref.name, is_narrower_than, package.ref.name⟩
```
