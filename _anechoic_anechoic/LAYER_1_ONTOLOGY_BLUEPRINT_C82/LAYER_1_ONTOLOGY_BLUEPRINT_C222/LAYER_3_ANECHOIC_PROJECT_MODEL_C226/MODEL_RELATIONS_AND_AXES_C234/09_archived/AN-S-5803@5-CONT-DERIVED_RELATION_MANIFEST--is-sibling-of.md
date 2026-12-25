---
Atom Family: SPEC
Atom ID: AN-S-5803
Concern:
  Subject: is_sibling_of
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
  - AN-S-5803@4
  - AN-S-5803@1
  - AN-S-5803@2
  - AN-S-5803@3
State:
  Status: archived
  Version: 5
---

## Summary

is_sibling_of

## Meaning

Relate two distinct Packages with the same immediate parent.
Derive both directions from the shared parent.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5834
import Anechoic.Atoms.AN_S_5794
import Anechoic.Atoms.AN_S_5823
def is_sibling_of : Relation where
  name := "is_sibling_of"
  endpoints := [
    { source := { level := .instances, allowed_types := [package_model_address] }
      target := { level := .instances, allowed_types := [package_model_address] } }
  ]
  definition := .from_evidence "AN-S-4865"

def is_sibling_of_parent : ModelRelationFact :=
  relation_model_parent is_sibling_of
```
