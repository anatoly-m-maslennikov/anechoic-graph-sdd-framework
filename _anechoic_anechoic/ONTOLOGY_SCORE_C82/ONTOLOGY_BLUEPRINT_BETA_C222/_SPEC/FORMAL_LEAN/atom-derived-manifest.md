## Summary

Derived Property Manifest

## Meaning

Derived groups read-only Atom values computed from their source data.

## Formal Manifest

```lean
namespace Atom

def derived : PropertyManifest where
  property := ⟨"Derived"⟩
  subject := .owned (.node atom.ref)
  after := some ⟨some atom.ref, ["Content"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom
```
