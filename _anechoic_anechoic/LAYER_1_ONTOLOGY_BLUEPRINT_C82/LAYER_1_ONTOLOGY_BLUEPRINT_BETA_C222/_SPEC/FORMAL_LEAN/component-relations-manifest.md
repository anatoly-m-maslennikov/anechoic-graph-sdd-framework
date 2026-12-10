## Summary

Component Relations Property

## Meaning

Relations groups links to formal Spec sections and owned API Endpoints.

## Formal Manifest

```lean
namespace Component

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parameters"]⟩
  value := { cardinality := exactly 0 }

end Component
```
