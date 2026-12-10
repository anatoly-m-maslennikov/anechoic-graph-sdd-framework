---
Atom Family: SPEC
Atom ID: AN-S-5790
Concern:
  Subject: is_derived_from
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
  - AN-S-5790@1
  - AN-S-5790@2
State:
  Status: archived
  Version: 3
---

## Summary

is_derived_from

## Meaning

Relate a derived Artifact to the Carrier content it used.
The target identifies the exact source content version.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def is_derived_from : Relation where
  name := "is_derived_from"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//Derived"] }
      target := { level := .instances, allowed_types := ["Carrier"], reference_form := some "exact_source_content_version" } }
  ]
  definition := .from_evidence "AN-S-2680"

def is_derived_from_parent : ModelRelationFact :=
  relation_model_parent is_derived_from
```
