## Summary

Ticket Asset Group Manifest

## Meaning

An Asset belongs to the Ticket family. Its Template selects the `A` filename code.
The code changes only the filename marker. The Atom ID and its references keep their own identity.

## Formal Manifest

```lean
def ticket_asset_parent : ModelRelationFact :=
  ⟨ticket_atom_parent.source ++ "//Asset", is_narrower_than, ticket_atom_parent.source⟩

def ticket_filename_code (template : AtomTemplate) : Option String :=
  if template.scope != .ticket then none
  else some (if template.ref.name.startsWith (ticket_asset_parent.source ++ "//") then "A" else "T")
```
