---
Atom Family: SPEC
Atom ID: AN-S-5715
Concern:
  Subject: Policy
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
  - AN-S-5715@1
  - AN-S-5715@2
  - AN-S-5715@3
State:
  Status: archived
  Version: 4
---

## Summary

Policy Template Manifest

## Meaning

A Policy states a rule for its declared scope.
Its stored Template value is policy.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5707
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def policy_template : AtomTemplate where
  name := "Policy"
  scope := .project
  parent := spec_atom_family.1
  token := "policy"

def policy_template_parent : ModelRelationFact :=
  ⟨policy_template.ref.name, is_narrower_than, policy_template.parent.name⟩
```
