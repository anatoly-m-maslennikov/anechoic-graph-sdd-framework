## Summary

Graph/Node//Ephemeral//Session Context.LLM Provider Manifest

## Meaning

LLM Provider names the provider used by the session.

## Formal Manifest

```lean
namespace «Graph/Node//Ephemeral//Session Context»

def llm_provider : PropertyManifest where
  property := ⟨"LLM Provider"⟩
  subject := .owned (.node session_context.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»
```
