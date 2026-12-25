---
Atom Family: SPEC
Atom ID: AN-S-5716
Concern:
  Subject: Project Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure
    Manifest//Component Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5716@1
  - AN-S-5716@2
  - AN-S-5716@3
State:
  Status: archived
  Version: 4
---

## Summary

Project Manifest Template

## Meaning

A Project Manifest is a Component Manifest for the Project root.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5709
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def project_manifest_template : AtomTemplate where
  name := "Project Manifest"
  scope := .project
  parent := component_manifest_template.ref
  token := "project_manifest"

def project_manifest_template_parent : ModelRelationFact :=
  ⟨project_manifest_template.ref.name, is_narrower_than, project_manifest_template.parent.name⟩
```
