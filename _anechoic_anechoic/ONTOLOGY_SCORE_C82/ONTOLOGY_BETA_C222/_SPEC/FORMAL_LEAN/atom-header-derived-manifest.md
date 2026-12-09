## Summary

Derived Property Manifest

## Meaning

Header Derived groups computed identity values.

## Formal Manifest

```lean
namespace Atom.Header

def derived : PropertyManifest where
  property := ⟨"Derived"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Container")
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Header
```
