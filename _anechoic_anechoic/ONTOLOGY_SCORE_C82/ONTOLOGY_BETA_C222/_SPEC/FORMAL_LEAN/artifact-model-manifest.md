## Summary

Artifact Model Manifest

## Meaning

An Artifact carries content or structure.

## Formal Manifest

```lean
def artifact : Node where
  ref := ⟨node_parent.source ++ "//Artifact"⟩
  properties := []
  authority := "SSOT"

def artifact_parent : ModelRelationFact :=
  ⟨artifact.ref.name, is_narrower_than, node_parent.source⟩
```
