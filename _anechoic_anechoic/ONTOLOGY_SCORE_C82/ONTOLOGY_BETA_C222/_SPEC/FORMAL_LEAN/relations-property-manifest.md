# Header.Relations

## Meaning

Group Relation-named Properties under Header.
Each named Property declares its own Authority and target rules.

## Formal Manifest

```lean
namespace Atom.Header

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := ⟨0, some 1⟩
  after := some ⟨some atom.ref, ["Header", "Context"]⟩
  value := { cardinality := exactly 0 }

end Atom.Header
```

## Formal Validation

```lean
theorem atom_relations_cardinalities :
    (Atom.Header.relations.cardinality, Atom.Header.relations.value.cardinality) =
    (⟨0, some 1⟩, exactly 0) := rfl
```

```lean
theorem atom_relations_follow_context : Atom.Header.relations.after = some Atom.Header.context.ref := rfl
```
