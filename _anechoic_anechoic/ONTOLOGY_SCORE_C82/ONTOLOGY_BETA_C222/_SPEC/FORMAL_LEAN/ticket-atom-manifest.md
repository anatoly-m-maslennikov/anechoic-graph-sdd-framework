# Ticket Atom Manifest

## Meaning

A Ticket is the Ticket family of Atom.
Its family value selects Ticket status rules.

## Formal Manifest

```lean
def ticket_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket", is_narrower_than, atom.ref.name⟩

def ticket_atom_family : NodeRef × AtomFamily :=
  (⟨ticket_atom_parent.source⟩, .ticket)
```

## Formal Validation

```lean
theorem ticket_atom_binding_valid :
    (ticket_atom_parent.relation.name, ticket_atom_parent.target) =
      (is_narrower_than.name, atom.ref.name) ∧
    ticket_atom_family = (⟨ticket_atom_parent.source⟩, .ticket) := ⟨rfl, rfl⟩
```
