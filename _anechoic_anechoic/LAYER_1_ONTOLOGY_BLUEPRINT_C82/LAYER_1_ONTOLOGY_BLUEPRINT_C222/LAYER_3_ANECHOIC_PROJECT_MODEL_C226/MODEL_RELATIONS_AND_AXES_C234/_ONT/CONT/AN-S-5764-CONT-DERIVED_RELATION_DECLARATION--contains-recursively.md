---
Atom Family: SPEC
Atom ID: AN-S-5764
Concern:
  Subject: contains_recursively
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
  - AN-S-5764@4
  - AN-S-5764@1
  - AN-S-5764@2
  - AN-S-5764@3
State:
  Status: active
  Version: 5
---

## Summary

contains_recursively

## Meaning

Relate a container to any member reached through one or more contains edges.
Materialize recursive containment in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def contains_recursively : Relation where
  name := "contains_recursively"
  endpoints := [
    { source := { level := .model_entities_or_instances }
      target := { level := .model_entities_or_instances } }
  ]
  definition := .transitive_closure_of "contains"

def contains_recursively_parent : ModelRelationFact :=
  relation_model_parent contains_recursively

end Anechoic.RelationModel
```
