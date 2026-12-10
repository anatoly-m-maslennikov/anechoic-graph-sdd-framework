## Summary

Project Realization Model Manifest

## Meaning

A Project Realization groups the implementation of a Project.

## Formal Manifest

```lean
def project_realization : Node where
  ref := ⟨package.ref.name ++ "//Project Realization"⟩
  properties := []
  authority := "SSOT"

def project_realization_parent : ModelRelationFact :=
  ⟨project_realization.ref.name, is_narrower_than, package.ref.name⟩
```
