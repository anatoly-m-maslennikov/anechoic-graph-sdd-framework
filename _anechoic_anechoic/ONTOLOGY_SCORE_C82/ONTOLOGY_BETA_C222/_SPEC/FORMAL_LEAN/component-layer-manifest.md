## Summary

Component Layer Manifest

## Meaning

Layer is the integer position of an ordered Component among its siblings.

## Formal Manifest

```lean
namespace Component.Parameters

def layer : PropertyManifest where
  property := ⟨"Layer"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Ordering")
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Component.Parameters
```
