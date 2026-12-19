---
Atom Family: SPEC
Atom ID: AN-S-5788
Concern:
  Subject: IS_CONSTRAINT_FOR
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
  - AN-S-5788@4
  - AN-S-5788@1
  - AN-S-5788@2
  - AN-S-5788@3
State:
  Status: active
  Version: 5
---

## Summary

IS_CONSTRAINT_FOR

## Meaning

Link a Population Constraint to the Model Node whose instances it checks.
The link is declared with the Constraint.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_constraint_for : Relation where
  name := "IS_CONSTRAINT_FOR"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["PopulationConstraint"] }
      target := { level := .model_entities, allowed_types := ["Node"] } }
  ]
  definition := .ssot

def is_constraint_for_parent : ModelRelationFact :=
  relation_model_parent is_constraint_for

end Anechoic.RelationModel
```
