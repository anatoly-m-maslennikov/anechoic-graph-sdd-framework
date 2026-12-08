## Summary

Component Layer Manifest

## Meaning

Layer is the integer position of an ordered Component among its siblings.

## Formal Manifest

```lean
namespace Component

def layer : PropertyManifest where
  property := ⟨"Layer"⟩
  subject := .owned (.node component.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Component
```
