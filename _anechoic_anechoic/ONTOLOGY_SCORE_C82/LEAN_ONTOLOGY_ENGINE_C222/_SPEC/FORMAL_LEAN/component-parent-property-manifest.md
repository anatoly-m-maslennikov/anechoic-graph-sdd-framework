## Summary

Component Parent Property

## Meaning

Parent identifies the direct owning Component.
A top-level Component can omit Parent.

## Formal Manifest

```lean
namespace Component

def parent : PropertyManifest where
  property := ⟨"Parent"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Name"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => value.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component
```
