---
Atom Family: SPEC
Atom ID: AN-S-5789
Concern:
  Subject: IS_CONTAINED_BY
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
  - AN-S-5789@5
  - AN-S-5789@4
  - AN-S-5789@1
  - AN-S-5789@2
  - AN-S-5789@3
State:
  Status: archived
  Version: 6
---

## Summary

IS_CONTAINED_BY

## Meaning

Relate an Atom or Package instance to its direct Component container on a different Model branch.
A Model Manifest can place a declaration under any direct Model parent.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_manifest_package_model_address_manifest
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_contained_by : Relation where
  name := "IS_CONTAINED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Atom"] }
      target := { level := .instances, allowed_types := ["Component"] } },
    { source := { level := .instances, allowed_types := [package_model_address] }
      target := { level := .instances, allowed_types := ["Component"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ }
  ]

def is_contained_by_parent : ModelRelationFact :=
  relation_model_parent is_contained_by

end Anechoic.RelationModel
```
