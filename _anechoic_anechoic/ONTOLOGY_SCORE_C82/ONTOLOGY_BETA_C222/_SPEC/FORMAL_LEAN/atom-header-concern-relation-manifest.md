# Atom.Header.Concern.Relation Manifest

## Meaning

The Relation describes how the Subject relates to the target.
The concern declaration supplies the Relation name.

## Formal Manifest

```lean
namespace Atom.Header.Concern

def relation : PropertyManifest where
  property := ⟨"Relation"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  cardinality := ⟨0, some 1⟩
  after := some Atom.Header.Concern.path.ref
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern
```

## Formal Validation

```lean
theorem atom_header_concern_relation_shape :
    (Atom.Header.Concern.relation.cardinality, Atom.Header.Concern.relation.value.cardinality) = (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Concern.relation.value.format = String := ⟨rfl, rfl⟩
```
