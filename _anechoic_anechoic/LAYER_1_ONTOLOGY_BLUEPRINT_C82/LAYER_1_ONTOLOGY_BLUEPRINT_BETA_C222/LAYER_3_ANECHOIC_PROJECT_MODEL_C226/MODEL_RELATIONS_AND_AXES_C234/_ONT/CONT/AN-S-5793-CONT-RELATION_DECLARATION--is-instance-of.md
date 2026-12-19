---
Atom Family: SPEC
Atom ID: AN-S-5793
Concern:
  Subject: IS_INSTANCE_OF
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5793@4
  - AN-S-5793@1
  - AN-S-5793@2
  - AN-S-5793@3
State:
  Status: active
  Version: 5
---

## Summary

IS_INSTANCE_OF

## Meaning

Relate an instance to the Model entity that classifies it.
This applies to instances classified by the Model.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]

def is_instance_of_parent : ModelRelationFact :=
  relation_model_parent is_instance_of

end Anechoic.RelationModel
```
