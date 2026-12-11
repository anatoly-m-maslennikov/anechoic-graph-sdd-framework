---
Atom Family: SPEC
Atom ID: AN-S-5710
Concern:
  Subject: Decision
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5710@1
  - AN-S-5710@2
  - AN-S-5710@3
State:
  Status: archived
  Version: 4
---

## Summary

Decision Template Manifest

## Meaning

A Decision records a choice and its rationale.
It is the default Template for a Spec Atom.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5707
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def decision_template : AtomTemplate where
  name := "Decision"
  scope := .project
  parent := spec_atom_family.1
  token := "DECISION"
  aliases := ["decision"]
  default := true

def decision_template_parent : ModelRelationFact :=
  ⟨decision_template.ref.name, is_narrower_than, decision_template.parent.name⟩
```
