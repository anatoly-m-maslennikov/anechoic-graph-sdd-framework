# Atom.Header.Container Manifest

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

## Formal Validation

```lean
theorem atom_header_container_shape :
    (Atom.Header.container.cardinality, Atom.Header.container.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Header.container.value.format = AtomContainerRef := ⟨rfl, rfl⟩
```
