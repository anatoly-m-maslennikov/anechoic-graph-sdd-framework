## Summary

SSOT Model Manifest

## Meaning

An SSOT Artifact provides the source of truth for what it represents.

## Formal Manifest

```lean
def ssot_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//SSOT"⟩
  properties := []
  authority := "SSOT"

def ssot_artifact_parent : ModelRelationFact :=
  ⟨ssot_artifact.ref.name, is_narrower_than, artifact.ref.name⟩
```
