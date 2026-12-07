# Atom.Header.Context Manifest

## Meaning

Context groups the Atom’s authoring metadata.
The Template is one of its Properties.

## Formal Manifest

```lean
namespace Atom.Header

def context : PropertyManifest where
  property := ⟨"Context"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := ⟨0, some 1⟩
  value := { cardinality := exactly 0 }

end Atom.Header
```

## Formal Validation

```lean
theorem atom_header_context_cardinalities :
    (Atom.Header.context.cardinality, Atom.Header.context.value.cardinality) =
    (⟨0, some 1⟩, exactly 0) := rfl
```
