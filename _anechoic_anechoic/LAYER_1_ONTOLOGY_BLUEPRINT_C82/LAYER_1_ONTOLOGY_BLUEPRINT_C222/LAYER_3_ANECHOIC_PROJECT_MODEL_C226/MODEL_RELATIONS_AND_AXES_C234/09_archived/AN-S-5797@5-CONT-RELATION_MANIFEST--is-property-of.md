---
Atom Family: SPEC
Atom ID: AN-S-5797
Concern:
  Subject: IS_PROPERTY_OF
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
  - AN-S-5797@4
  - AN-S-5797@1
  - AN-S-5797@2
  - AN-S-5797@3
State:
  Status: archived
  Version: 5
---

## Summary

IS_PROPERTY_OF

## Meaning

Bind an owned Property to one Node or Property.
Declare a global Property at Model scope.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_property_of : Relation where
  name := "IS_PROPERTY_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .model_entities, allowed_types := ["Node", "Property"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, other_count := some ⟨0, some 1⟩ }
  ]
  short_notations := [⟨.canonical, ".", .target_then_source⟩]

def is_property_of_parent : ModelRelationFact :=
  relation_model_parent is_property_of

end Anechoic.RelationModel
```
