---
Atom Family: SPEC
Atom ID: AN-S-5787
Concern:
  Subject: IS_CHILD_OF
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
  - AN-S-5787@5
  - AN-S-5787@4
  - AN-S-5787@1
  - AN-S-5787@2
  - AN-S-5787@3
State:
  Status: archived
  Version: 6
---

## Summary

IS_CHILD_OF

## Meaning

Relate an Atom, Component or Package instance to a parent in its own family. The parent has the same type or a broader type on its narrowing branch.
A top-level Component has no parent. A Package can also have a Component container.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_manifest_package_model_address_manifest
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_child_of : Relation where
  name := "IS_CHILD_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Atom"] }
      target := { level := .instances, allowed_types := ["Atom"] } },
    { source := { level := .instances, allowed_types := ["Component"] }
      target := { level := .instances, allowed_types := ["Component"] } },
    { source := { level := .instances, allowed_types := [package_model_address] }
      target := { level := .instances, allowed_types := [package_model_address] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ },
    { side := .source, applies_to := some "Component", other_count := some ⟨0, some 1⟩ }
  ]

def is_child_of_parent : ModelRelationFact :=
  relation_model_parent is_child_of

end Anechoic.RelationModel
```
