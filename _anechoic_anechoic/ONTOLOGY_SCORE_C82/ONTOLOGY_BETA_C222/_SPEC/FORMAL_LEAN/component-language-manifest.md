## Summary

Component Language Manifest

## Meaning

Language lists the implementation languages of a Component.
It accepts any language name. Components with no implementation can omit it.

## Formal Manifest

```lean
namespace Component.Parameters

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Runtime Role")
  value := { format := String, cardinality := ⟨1, none⟩, authority := some "SSOT" }

end Component.Parameters
```
