## Summary

Graph/Node//Ephemeral//Session Context.Harness Manifest

## Meaning

Harness names the tool that hosts the session.

## Formal Manifest

```lean
namespace «Graph/Node//Ephemeral//Session Context»

def harness : PropertyManifest where
  property := ⟨"Harness"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["LLM Provider"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»
```
