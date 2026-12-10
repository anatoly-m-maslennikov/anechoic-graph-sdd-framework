## Summary

Atom.Header.Context Manifest

## Meaning

Context groups the Atom’s authoring metadata.
The Template is one of its Properties.

## Formal Manifest

```lean
namespace Atom.Header

def context : PropertyManifest where
  property := ⟨"Context"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Derived")
  value := { cardinality := exactly 0 }

end Atom.Header
```
