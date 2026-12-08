# Atom.Header.Context.Label Manifest

## Meaning

Label gives an Atom an optional navigation value.
A Label has one String value when present.

## Formal Manifest

```lean
namespace Atom.Header.Context

def label : PropertyManifest where
  property := ⟨"Label"⟩
  subject := .owned (.property Atom.Header.context.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context
```

## Formal Validation

```lean
theorem atom_header_context_label_shape :
    (Atom.Header.Context.label.cardinality, Atom.Header.Context.label.value.cardinality) =
      (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Context.label.value.format = String := ⟨rfl, rfl⟩
```
