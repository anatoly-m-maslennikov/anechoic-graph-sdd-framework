## Summary

Atom.Header.Atom ID Manifest

## Meaning

Atom ID identifies the Atom across Versions.
A reference to a specific revision pairs Atom ID with Version.

## Formal Manifest

```lean
namespace Atom.Header

def id : PropertyManifest where
  property := ⟨"Atom ID"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "Atom Family"]⟩
  value := { format := String, authority := some "SSOT", cardinality := exactly 1 }

end Atom.Header
```
