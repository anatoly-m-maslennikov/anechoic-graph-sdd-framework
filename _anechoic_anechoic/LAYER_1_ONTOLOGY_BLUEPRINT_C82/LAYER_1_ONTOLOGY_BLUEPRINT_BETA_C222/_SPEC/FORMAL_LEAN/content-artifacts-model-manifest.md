## Summary

Content Artifacts Model Manifest

## Meaning

Realization Content Artifacts group Modules, Assets, and Prompts.

## Formal Manifest

```lean
def content_artifacts : Node where
  ref := ⟨realization.ref.name ++ "/Content Artifacts"⟩
  properties := []
  authority := "SSOT"

def content_artifacts_parent : ModelRelationFact :=
  ⟨content_artifacts.ref.name, is_contained_by, realization.ref.name⟩
```
