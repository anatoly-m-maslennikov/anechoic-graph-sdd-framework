---
Atom Family: SPEC
Atom ID: AN-S-5718
Concern:
  Subject: Solution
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
  - AN-S-5718@1
  - AN-S-5718@2
  - AN-S-5718@3
State:
  Status: archived
  Version: 4
---

## Summary

Solution Template Manifest

## Meaning

A Solution describes how a Component satisfies its API Contract.
The Solution is a separate Spec Atom.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5707
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def solution_template : AtomTemplate where
  name := "Solution"
  scope := .project
  parent := spec_atom_family.1
  token := "solution"

def solution_template_parent : ModelRelationFact :=
  ⟨solution_template.ref.name, is_narrower_than, solution_template.parent.name⟩
```
