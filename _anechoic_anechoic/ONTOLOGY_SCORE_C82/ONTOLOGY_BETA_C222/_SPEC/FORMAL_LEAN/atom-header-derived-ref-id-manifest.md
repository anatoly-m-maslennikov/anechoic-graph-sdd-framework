## Summary

Ref ID Property Manifest

## Meaning

Ref ID identifies an exact Atom revision. It derives from Atom ID, Version, and Status.

## Formal Manifest

```lean
namespace Atom.Header.Derived

def ref_id : PropertyManifest where
  property := ⟨"Ref ID"⟩
  subject := .owned (.property Atom.Header.derived.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Header.Derived
```
