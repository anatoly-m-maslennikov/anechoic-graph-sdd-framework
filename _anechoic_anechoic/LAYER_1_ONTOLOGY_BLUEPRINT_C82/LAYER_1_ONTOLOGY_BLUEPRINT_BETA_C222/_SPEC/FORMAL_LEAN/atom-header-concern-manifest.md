## Summary

Atom.Header.Concern Manifest

## Meaning

Concern identifies what the Atom addresses.
Its own Properties carry the subject, path, and relation.

## Formal Manifest

```lean
namespace Atom.Header

def concern : PropertyManifest where
  property := ⟨"Concern"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Atom ID")
  value := { cardinality := exactly 0 }

end Atom.Header
```
