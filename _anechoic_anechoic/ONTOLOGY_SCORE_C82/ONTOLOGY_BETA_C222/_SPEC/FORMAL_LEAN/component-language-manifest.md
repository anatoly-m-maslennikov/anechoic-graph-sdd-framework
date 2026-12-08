## Summary

Component Language Manifest

## Meaning

Language lists the implementation languages of a Component.
It accepts any language name. Components with no implementation can omit it.

## Formal Manifest

```lean
namespace Component

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.node component.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := ⟨1, none⟩, authority := some "SSOT" }

end Component
```
