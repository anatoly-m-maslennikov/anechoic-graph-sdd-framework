# Atom.Content Manifest

## Meaning

Content holds the body of an Atom.
Its nested Properties carry the values.

## Formal Manifest

```lean
namespace Atom

def content : PropertyManifest where
  property := ⟨"Content"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  after := some Atom.header.ref
  value := { cardinality := exactly 0 }

end Atom
```

## Formal Validation

```lean
theorem atom_content_cardinalities :
    (Atom.content.cardinality, Atom.content.value.cardinality) =
    (exactly 1, exactly 0) := rfl
```
