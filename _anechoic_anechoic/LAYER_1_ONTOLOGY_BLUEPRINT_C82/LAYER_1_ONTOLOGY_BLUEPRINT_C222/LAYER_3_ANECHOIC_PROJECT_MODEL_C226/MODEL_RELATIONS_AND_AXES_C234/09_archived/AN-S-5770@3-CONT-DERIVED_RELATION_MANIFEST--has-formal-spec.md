---
Atom Family: SPEC
Atom ID: AN-S-5770
Concern:
  Subject: has_formal_spec
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5770@1
  - AN-S-5770@2
State:
  Status: archived
  Version: 3
---

## Summary

has_formal_spec

## Meaning

Relate a Component to a formal section in its Active Spec.
Each target identifies an Atom ID, a Version, and a section.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def has_formal_spec : Relation where
  name := "has_formal_spec"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Component"] }
      target := {
        level := .instances
        allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"]
        reference_form := some "atom_id_version_section"
      } }
  ]
  definition := .from_evidence "Component Formal Spec References"

def has_formal_spec_parent : ModelRelationFact :=
  relation_model_parent has_formal_spec
```
