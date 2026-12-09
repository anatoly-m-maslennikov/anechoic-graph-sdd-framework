## Summary

Component Parameters Property

## Meaning

Parameters groups the Component's ordering, execution, and implementation language.

## Formal Manifest

```lean
namespace Component

def parameters : PropertyManifest where
  property := ⟨"Parameters"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parent"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Component
```
