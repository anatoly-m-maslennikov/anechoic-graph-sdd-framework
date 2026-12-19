---
Atom Family: SPEC
Atom ID: AN-S-5808
Concern:
  Subject: publishes_events_consumed_by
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
  - AN-S-5808@5
  - AN-S-5808@4
  - AN-S-5808@1
  - AN-S-5808@2
  - AN-S-5808@3
State:
  Status: active
  Version: 6
---

## Summary

publishes_events_consumed_by

## Meaning

Relate a publishing Package to a consuming Package.
Their evidence binds the same event type and channel.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_package_model_address_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def publishes_events_consumed_by : Relation where
  name := "publishes_events_consumed_by"
  endpoints := [
    { source := { level := .instances, allowed_types := [package_model_address] }
      target := { level := .instances, allowed_types := [package_model_address] } }
  ]
  definition := .from_evidence "AN-S-4876"

def publishes_events_consumed_by_parent : ModelRelationFact :=
  relation_model_parent publishes_events_consumed_by

end Anechoic.RelationModel
```
