# Atom.Header.Concern Manifest

## Meaning

Concern identifies what the Atom addresses.
Its own Properties carry the subject, path, and relation.

## Formal Manifest

```lean
namespace Atom.Header

def concern : PropertyManifest where
  property := ⟨"Concern"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := ⟨0, some 1⟩
  after := some Atom.Header.id.ref
  value := { cardinality := exactly 0 }

end Atom.Header
```

## Formal Validation

```lean
theorem atom_header_concern_cardinalities :
    (Atom.Header.concern.cardinality, Atom.Header.concern.value.cardinality) =
    (⟨0, some 1⟩, exactly 0) := rfl
```
