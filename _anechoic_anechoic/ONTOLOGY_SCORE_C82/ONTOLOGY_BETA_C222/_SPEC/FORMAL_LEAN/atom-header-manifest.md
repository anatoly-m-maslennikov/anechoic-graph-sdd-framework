# Atom.Header Manifest

## Meaning

Header holds an Atom's identifying and descriptive Properties.
Its nested Properties carry the values.

## Formal Manifest

```lean
namespace Atom

def header : PropertyManifest where
  property := ⟨"Header"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom
```

## Formal Validation

```lean
theorem atom_header_cardinalities :
    (Atom.header.cardinality, Atom.header.value.cardinality) =
    (exactly 1, exactly 0) := rfl
```
