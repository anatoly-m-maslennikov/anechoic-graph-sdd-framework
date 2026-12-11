---
Atom Family: SPEC
Atom ID: AN-S-5741
Concern:
  Subject: Spec Proposal
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Asset
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5741@1
  - AN-S-5741@2
  - AN-S-5741@3
State:
  Status: archived
  Version: 4
---

## Summary

Spec Proposal Template Manifest

## Meaning

A Spec Proposal records the scope, proposal, and details of a proposed change.
It belongs to the Ticket Asset group.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5729
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def spec_proposal_template : AtomTemplate where
  name := "Spec Proposal"
  scope := .ticket
  parent := ⟨ticket_asset_parent.source⟩
  token := "spec_proposal"

def spec_proposal_template_parent : ModelRelationFact :=
  ⟨spec_proposal_template.ref.name, is_narrower_than, spec_proposal_template.parent.name⟩
```
