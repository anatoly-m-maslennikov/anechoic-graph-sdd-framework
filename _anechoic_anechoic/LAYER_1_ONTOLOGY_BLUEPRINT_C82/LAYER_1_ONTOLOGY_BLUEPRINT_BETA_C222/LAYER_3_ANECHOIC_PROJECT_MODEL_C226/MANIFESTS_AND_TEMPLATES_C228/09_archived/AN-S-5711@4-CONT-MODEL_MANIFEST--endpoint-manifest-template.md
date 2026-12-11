---
Atom Family: SPEC
Atom ID: AN-S-5711
Concern:
  Subject: Endpoint Manifest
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
  - AN-S-5711@1
  - AN-S-5711@2
  - AN-S-5711@3
State:
  Status: archived
  Version: 4
---

## Summary

Endpoint Manifest Template

## Meaning

An Endpoint Manifest declares the interface and implementation of one API Endpoint.
Its Spec Atom belongs to the owning Component.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5714
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def endpoint_manifest_template : AtomTemplate where
  name := "Endpoint Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "endpoint_manifest"

def endpoint_manifest_template_parent : ModelRelationFact :=
  ⟨endpoint_manifest_template.ref.name, is_narrower_than, endpoint_manifest_template.parent.name⟩
```
