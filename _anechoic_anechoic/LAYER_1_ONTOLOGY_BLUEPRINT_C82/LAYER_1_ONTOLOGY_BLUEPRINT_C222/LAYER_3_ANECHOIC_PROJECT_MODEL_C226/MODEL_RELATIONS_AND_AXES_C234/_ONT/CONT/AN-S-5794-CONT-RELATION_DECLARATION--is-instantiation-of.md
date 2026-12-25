---
Atom Family: SPEC
Atom ID: AN-S-5794
Concern:
  Subject: IS_INSTANTIATION_OF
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
  - AN-S-5794@4
  - AN-S-5794@1
  - AN-S-5794@2
  - AN-S-5794@3
State:
  Status: active
  Version: 5
---

## Summary

IS_INSTANTIATION_OF

## Meaning

Classify a Project Model declaration by its abstract Model kind.
The target is an abstract kind in the Metamodel.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_instantiation_of : Relation where
  name := "IS_INSTANTIATION_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Graph/Node"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Node"] } },
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .metamodel_entities, allowed_types := ["Property"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Relation"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Relation"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Axis", "Graph/Axis//Meta Axis"] } }
  ]
  definition := .ssot

def relation_model_parent (relation : Relation) : ModelRelationFact :=
  ⟨relation_model_id relation, is_instantiation_of, relation_classifier⟩

def is_instantiation_of_parent : ModelRelationFact :=
  relation_model_parent is_instantiation_of

end Anechoic.RelationModel
```
