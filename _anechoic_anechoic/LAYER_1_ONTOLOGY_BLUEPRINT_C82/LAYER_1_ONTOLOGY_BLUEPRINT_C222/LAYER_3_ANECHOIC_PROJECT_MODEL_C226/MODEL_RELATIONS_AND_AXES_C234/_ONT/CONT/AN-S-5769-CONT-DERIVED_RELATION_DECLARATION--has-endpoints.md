---
Atom Family: SPEC
Atom ID: AN-S-5769
Concern:
  Subject: has_endpoints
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
  - AN-S-5769@4
  - AN-S-5769@1
  - AN-S-5769@2
  - AN-S-5769@3
State:
  Status: active
  Version: 5
---

## Summary

has_endpoints

## Meaning

Relate a Component to the API Endpoints it directly owns.
The Endpoint Parent supplies the ownership.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def has_endpoints : Relation where
  name := "has_endpoints"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Component"] }
      target := { level := .instances, allowed_types := ["Endpoint"] } }
  ]
  definition := .from_evidence "Component Endpoint References"

def has_endpoints_parent : ModelRelationFact :=
  relation_model_parent has_endpoints

end Anechoic.RelationModel
```
