## Summary

Carrier Property Manifest

## Meaning

Carrier groups the expected materialization of the Atom.

## Formal Manifest

```lean
namespace Atom.Derived

def carrier : PropertyManifest where
  property := ⟨"Carrier"⟩
  subject := .owned (.property Atom.derived.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Derived
```
