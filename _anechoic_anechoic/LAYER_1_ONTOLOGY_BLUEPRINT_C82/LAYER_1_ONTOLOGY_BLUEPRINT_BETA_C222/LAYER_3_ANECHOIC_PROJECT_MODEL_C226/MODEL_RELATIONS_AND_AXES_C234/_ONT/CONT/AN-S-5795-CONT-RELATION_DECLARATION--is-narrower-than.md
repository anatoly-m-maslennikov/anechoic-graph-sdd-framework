---
Atom Family: SPEC
Atom ID: AN-S-5795
Concern:
  Subject: IS_NARROWER_THAN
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
  - AN-S-5795@4
  - AN-S-5795@1
  - AN-S-5795@2
  - AN-S-5795@3
State:
  Status: active
  Version: 5
---

## Summary

IS_NARROWER_THAN

## Meaning

Relate a narrower Model kind to its broader kind.
The narrower kind inherits applicable Property and Relation constraints.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_narrower_than : Relation where
  name := "IS_NARROWER_THAN"
  endpoints := [
    { source := { level := .model_entities }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  acyclic := true
  short_notations := [⟨.canonical, "<//", .source_then_target⟩]

def is_narrower_than_parent : ModelRelationFact :=
  relation_model_parent is_narrower_than

end Anechoic.RelationModel
```
