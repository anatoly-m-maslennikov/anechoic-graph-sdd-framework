---
Atom Family: SPEC
Atom ID: AN-S-5730
Concern:
  Subject: Ticket
  Path: Atom
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5730@1
State:
  Status: archived
  Version: 2
---

## Summary

Ticket Atom Manifest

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
