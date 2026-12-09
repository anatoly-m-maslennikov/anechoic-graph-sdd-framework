## Summary

Atom.Header.Container Manifest

## Meaning

The Container identifies the Atom’s direct container.
It selects a Component or an Atom.

## Formal Manifest

```lean
namespace Atom.Header

def container : PropertyManifest where
  property := ⟨"Container"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Concern")
  cardinality := exactly 1
  value := { format := AtomContainerRef, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header
```
