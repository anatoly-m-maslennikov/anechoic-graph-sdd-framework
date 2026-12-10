## Summary

Component ID Manifest

## Meaning

The ID identifies the Component across name and folder changes.

## Formal Manifest

```lean
namespace Component

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node component.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun (text : String) => text.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component
```
