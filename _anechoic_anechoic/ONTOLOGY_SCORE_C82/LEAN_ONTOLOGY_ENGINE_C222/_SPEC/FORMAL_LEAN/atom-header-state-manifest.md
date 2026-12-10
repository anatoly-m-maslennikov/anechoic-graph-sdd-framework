## Summary

Atom.Header.State Manifest

## Meaning

State groups the Atom's lifecycle Properties.
Its nested Properties carry the values.

## Formal Manifest

```lean
namespace Atom.Header

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Relations")
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom.Header
```
