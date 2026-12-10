## Summary

Atom.Header.Concern.Relation Manifest

## Meaning

The Relation describes how the Subject relates to the target.
The concern declaration supplies the Relation name.

## Formal Manifest

```lean
namespace Atom.Header.Concern

def relation : PropertyManifest where
  property := ⟨"Relation"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  after := some (Atom.Header.concern.ref.child "Path")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern
```
