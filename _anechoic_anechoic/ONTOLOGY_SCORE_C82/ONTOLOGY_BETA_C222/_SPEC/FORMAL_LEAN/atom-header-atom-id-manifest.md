# Atom.Header.Atom ID Manifest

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

## Formal Validation

```lean
theorem atom_header_atom_id_shape :
    (Atom.Header.id.cardinality, Atom.Header.id.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Header.id.value.format = String := ⟨rfl, rfl⟩
```

```lean
theorem atom_id_is_identity : Atom.Header.id.ref = atom_identity := rfl
```
