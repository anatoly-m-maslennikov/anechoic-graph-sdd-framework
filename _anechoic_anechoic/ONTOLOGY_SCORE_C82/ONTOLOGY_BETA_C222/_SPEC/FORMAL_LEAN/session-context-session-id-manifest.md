## Summary

Graph/Node//Ephemeral//Session Context.Session ID Manifest

## Meaning

Session ID identifies the live session.

## Formal Manifest

```lean
namespace «Graph/Node//Ephemeral//Session Context»

def session_id : PropertyManifest where
  property := ⟨"Session ID"⟩
  subject := .owned (.node session_context.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»
```
