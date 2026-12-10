---
Atom Family: SPEC
Atom ID: AN-S-5807
Concern:
  Subject: IS_WORK_REPORT_FOR
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5807@1
  - AN-S-5807@2
State:
  Status: archived
  Version: 3
---

## Summary

IS_WORK_REPORT_FOR

## Meaning

Relate a Work Report to the Task whose execution it records.
Name exactly one Task by its stable Atom ID.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def is_work_report_for : Relation where
  name := "IS_WORK_REPORT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Asset//Work Report"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Task"], reference_form := some "base_atom_id" } }
  ]
  definition := .ssot
  endpoint_constraints := [
    { side := .source, other_count := some ⟨1, some 1⟩ }
  ]

def is_work_report_for_parent : ModelRelationFact :=
  relation_model_parent is_work_report_for
```
