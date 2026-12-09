## Summary

Session Context Model Manifest

## Meaning

Session Context describes a live session. Its Properties are optional.

## Formal Manifest

```lean
def session_context : Node where
  ref := ⟨ephemeral.ref.name ++ "//Session Context"⟩
  properties := ["Session ID", "Project Folder", "LLM Provider", "Harness", "Created At", "Last Updated"]
  authority := "SSOT"

def session_context_parent : ModelRelationFact :=
  ⟨session_context.ref.name, is_narrower_than, ephemeral.ref.name⟩
```
