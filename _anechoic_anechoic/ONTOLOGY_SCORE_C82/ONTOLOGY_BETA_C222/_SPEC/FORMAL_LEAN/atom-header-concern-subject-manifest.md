# Atom.Header.Concern.Subject Manifest

## Meaning

The Subject names the concern addressed by the Atom.
Use the name from the Atom’s concern declaration.

## Formal Manifest

```lean
namespace Atom.Header.Concern

def subject : PropertyManifest where
  property := ⟨"Subject"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern
```

## Formal Validation

```lean
theorem atom_header_concern_subject_shape :
    (Atom.Header.Concern.subject.cardinality, Atom.Header.Concern.subject.value.cardinality) = (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Concern.subject.value.format = String := ⟨rfl, rfl⟩
```
