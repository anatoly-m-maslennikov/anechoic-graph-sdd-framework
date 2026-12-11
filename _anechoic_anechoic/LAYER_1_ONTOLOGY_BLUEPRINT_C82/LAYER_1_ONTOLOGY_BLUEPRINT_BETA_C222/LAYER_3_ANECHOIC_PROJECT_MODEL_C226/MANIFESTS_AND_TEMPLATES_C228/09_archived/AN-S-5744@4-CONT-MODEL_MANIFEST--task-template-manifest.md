---
Atom Family: SPEC
Atom ID: AN-S-5744
Concern:
  Subject: Task
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5744@1
  - AN-S-5744@2
  - AN-S-5744@3
State:
  Status: archived
  Version: 4
---

## Summary

Task Template Manifest

## Meaning

A Task records planned work.
Epic narrows Task to a larger unit of work.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5730
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def task_template : AtomTemplate where
  name := "Task"
  scope := .ticket
  parent := ticket_atom_family.1
  token := "task"

def task_template_parent : ModelRelationFact :=
  ⟨task_template.ref.name, is_narrower_than, task_template.parent.name⟩
```
