---
Atom Family: SPEC
Atom ID: AN-S-5804
Concern:
  Subject: IS_SOLUTION_FOR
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
  - AN-S-5804@4
  - AN-S-5804@1
  - AN-S-5804@2
  - AN-S-5804@3
State:
  Status: active
  Version: 5
---

## Summary

IS_SOLUTION_FOR

## Meaning

Relate an Atom to the Contract whose guarantee it implements.
The target identifies the guarantee the source addresses.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_solution_for : Relation where
  name := "IS_SOLUTION_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract"] } }
  ]
  definition := .ssot

def is_solution_for_parent : ModelRelationFact :=
  relation_model_parent is_solution_for

end Anechoic.RelationModel
```
