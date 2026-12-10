---
Atom Family: SPEC
Atom ID: AN-S-5709
Concern:
  Subject: Component Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure
    Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5709@1
  - AN-S-5709@2
State:
  Status: archived
  Version: 3
---

## Summary

Component Manifest Template Manifest

## Meaning

A Component Manifest identifies a Component.
It carries its Boundaries and API Contract.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5714
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5795
def component_manifest_template : AtomTemplate where
  name := "Component Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "component_manifest"

def component_manifest_template_parent : ModelRelationFact :=
  ⟨component_manifest_template.ref.name, is_narrower_than, component_manifest_template.parent.name⟩
```
