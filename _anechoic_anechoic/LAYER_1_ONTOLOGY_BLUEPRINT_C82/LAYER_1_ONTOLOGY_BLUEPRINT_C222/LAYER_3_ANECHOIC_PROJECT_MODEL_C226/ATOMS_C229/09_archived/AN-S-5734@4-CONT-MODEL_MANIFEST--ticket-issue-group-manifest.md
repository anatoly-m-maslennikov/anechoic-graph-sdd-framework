---
Atom Family: SPEC
Atom ID: AN-S-5734
Concern:
  Subject: Issue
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
  - AN-S-5734@1
  - AN-S-5734@2
  - AN-S-5734@3
State:
  Status: archived
  Version: 4
---

## Summary

Ticket Issue Group Manifest

## Meaning

An Issue records a question, defect, problem, opportunity, or risk.
The Issue Template accepts an optional navigation label.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5730
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def issue_template : AtomTemplate where
  name := "Issue"
  scope := .ticket
  parent := ticket_atom_family.1
  token := "issue"

def ticket_issue_parent : ModelRelationFact :=
  ⟨issue_template.ref.name, is_narrower_than, issue_template.parent.name⟩
```
