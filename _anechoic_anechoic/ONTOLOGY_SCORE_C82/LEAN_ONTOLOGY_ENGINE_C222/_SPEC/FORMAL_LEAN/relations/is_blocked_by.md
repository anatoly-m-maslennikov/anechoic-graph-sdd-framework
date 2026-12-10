## Summary

IS_BLOCKED_BY

## Meaning

Relate a Ticket Atom to the Ticket Atom that blocks it.
Name the blocking Ticket by its stable Atom ID.

## Formal Manifest

```lean
def is_blocked_by : Relation where
  name := "IS_BLOCKED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"], reference_form := some "base_atom_id" } }
  ]
  definition := .ssot
  acyclic := true

def is_blocked_by_parent : ModelRelationFact :=
  relation_instance_parent is_blocked_by
```
