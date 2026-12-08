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
  cardinality := exactly 1
  after := some Atom.Header.concern.ref
  value := { format := AtomContainerRef, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header
```
