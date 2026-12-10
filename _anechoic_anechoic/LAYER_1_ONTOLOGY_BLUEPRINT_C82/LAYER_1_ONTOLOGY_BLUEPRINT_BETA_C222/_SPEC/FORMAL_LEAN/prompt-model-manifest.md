## Summary

Prompt Model Manifest

## Meaning

A Prompt provides instructions consumed by an agent.

## Formal Manifest

```lean
def prompt : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Prompt"⟩
  properties := []
  authority := "SSOT"

def prompt_parent : ModelRelationFact :=
  ⟨prompt.ref.name, is_contained_by, content_artifacts.ref.name⟩
```
