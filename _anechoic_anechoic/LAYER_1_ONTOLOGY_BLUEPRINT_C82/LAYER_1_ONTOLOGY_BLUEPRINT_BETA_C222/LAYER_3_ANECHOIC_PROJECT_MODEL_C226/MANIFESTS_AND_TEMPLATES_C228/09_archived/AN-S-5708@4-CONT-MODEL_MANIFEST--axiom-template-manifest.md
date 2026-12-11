---
Atom Family: SPEC
Atom ID: AN-S-5708
Concern:
  Subject: Axiom
  Path: ProjectModel
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5708@1
  - AN-S-5708@2
  - AN-S-5708@3
State:
  Status: archived
  Version: 4
---

## Summary

Axiom Template Manifest

## Meaning

An Axiom records a fundamental Project rule.
The Anechoic Model declares this Template.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5658
import Anechoic.Atoms.AN_S_5680
import Anechoic.Atoms.AN_S_5681
import Anechoic.Atoms.AN_S_5707
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def axiom_template : AtomTemplate where
  name := "Axiom"
  scope := .project
  parent := spec_atom_family.1
  token := "axiom"
  allows_omission := true

def axiom_template_parent : ModelRelationFact :=
  ⟨axiom_template.ref.name, is_narrower_than, axiom_template.parent.name⟩

def axiom_template_ownership : ModelRelationFact :=
  ⟨axiom_template.ref.name, is_contained_by, anechoic_project_model.address⟩
```
