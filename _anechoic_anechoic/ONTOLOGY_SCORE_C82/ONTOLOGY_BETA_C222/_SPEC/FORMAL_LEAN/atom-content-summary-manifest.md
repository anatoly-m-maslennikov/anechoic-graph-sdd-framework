# Atom.Content.Summary Manifest

## Meaning

Summary gives the Atom a short name.
It is carried within the Atom’s Content.

## Formal Manifest

```lean
namespace Atom.Content

def summary : PropertyManifest where
  property := ⟨"Summary"⟩
  subject := .owned (.property Atom.content.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Content
```

## Formal Validation

```lean
theorem atom_content_summary_shape :
    (Atom.Content.summary.cardinality, Atom.Content.summary.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Content.summary.value.format = String := ⟨rfl, rfl⟩
```
