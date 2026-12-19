---
Atom Family: SPEC
Atom ID: AN-S-5806
Concern:
  Subject: is_upstream_layer_for
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5806@5
  - AN-S-5806@4
  - AN-S-5806@1
  - AN-S-5806@2
  - AN-S-5806@3
State:
  Status: active
  Version: 6
---

## Summary

is_upstream_layer_for

## Meaning

Relate a Package to a higher-layer sibling in the same ordered group.
Derive the edge from the declared layer order.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_package_model_address_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_upstream_layer_for : Relation where
  name := "is_upstream_layer_for"
  endpoints := [
    { source := { level := .instances, allowed_types := [package_model_address] }
      target := { level := .instances, allowed_types := [package_model_address] } }
  ]
  definition := .from_evidence "AN-S-4866"

def is_upstream_layer_for_parent : ModelRelationFact :=
  relation_model_parent is_upstream_layer_for

end Anechoic.RelationModel
```
