## Summary

Ticket Asset Group Manifest

## Meaning

An Asset belongs to the Ticket family. Its Template describes a work report, analysis report, or proposal.

## Formal Manifest

```lean
def ticket_asset_parent : ModelRelationFact :=
  ⟨ticket_atom_parent.source ++ "//Asset", is_narrower_than, ticket_atom_parent.source⟩
```
