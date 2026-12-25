---
Atom Family: SPEC
Atom ID: AN-S-5729
Concern:
  Subject: Asset
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5729@1
  - AN-S-5729@2
  - AN-S-5729@3
State:
  Status: archived
  Version: 4
---

## Summary

Ticket Asset Group Manifest

## Meaning

An Asset belongs to the Ticket family. Its Template describes a work report, analysis report, or proposal.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5730
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5823
def ticket_asset_parent : ModelRelationFact :=
  ⟨ticket_atom_parent.source ++ "//Asset", is_narrower_than, ticket_atom_parent.source⟩
```
