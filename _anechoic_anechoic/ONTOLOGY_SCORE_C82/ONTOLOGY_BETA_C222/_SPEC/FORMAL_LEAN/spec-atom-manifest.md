# Specification Atom Manifest

## Meaning

A Specification is the Spec family of Atom.
Its family value selects Spec status rules.

## Formal Manifest

```lean
def spec_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", is_narrower_than, atom.ref.name⟩

def spec_atom_family : NodeRef × AtomFamily :=
  (⟨spec_atom_parent.source⟩, .spec)
```

## Formal Validation

```lean
theorem spec_atom_binding_valid :
    (spec_atom_parent.relation.name, spec_atom_parent.target) =
      (is_narrower_than.name, atom.ref.name) ∧
    spec_atom_family = (⟨spec_atom_parent.source⟩, .spec) := ⟨rfl, rfl⟩
```
