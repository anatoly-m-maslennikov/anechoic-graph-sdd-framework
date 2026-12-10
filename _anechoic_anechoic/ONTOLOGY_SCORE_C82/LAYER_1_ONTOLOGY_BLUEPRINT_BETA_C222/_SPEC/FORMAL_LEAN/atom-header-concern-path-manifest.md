## Summary

Atom.Header.Concern.Path Manifest

## Meaning

The Path locates the concern target.
It gives the Subject its context.

## Formal Manifest

```lean
namespace Atom.Header.Concern

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  after := some (Atom.Header.concern.ref.child "Subject")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern
```
