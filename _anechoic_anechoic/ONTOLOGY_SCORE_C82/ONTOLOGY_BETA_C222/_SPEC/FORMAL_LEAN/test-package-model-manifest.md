## Summary

Test Package Model Manifest

## Meaning

A Test Package groups implementation tests.

## Formal Manifest

```lean
def test_package : Node where
  ref := ⟨executable_package.ref.name ++ "//Test Package"⟩
  properties := []
  authority := "SSOT"

def test_package_parent : ModelRelationFact :=
  ⟨test_package.ref.name, is_narrower_than, executable_package.ref.name⟩
```
