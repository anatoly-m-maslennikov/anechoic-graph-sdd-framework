## Summary

Component Name Manifest

## Meaning

A Component has one display name.

## Formal Manifest

```lean
namespace Component

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun (text : String) => text.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component
```
