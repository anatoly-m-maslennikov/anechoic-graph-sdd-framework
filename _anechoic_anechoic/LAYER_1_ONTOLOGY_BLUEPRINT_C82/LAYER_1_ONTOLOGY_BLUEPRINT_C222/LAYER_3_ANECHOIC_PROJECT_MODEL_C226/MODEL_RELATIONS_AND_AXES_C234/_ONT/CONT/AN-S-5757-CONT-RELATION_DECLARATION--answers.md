---
Atom Family: SPEC
Atom ID: AN-S-5757
Concern:
  Subject: ANSWERS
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
  - AN-S-5757@4
  - AN-S-5757@1
  - AN-S-5757@2
  - AN-S-5757@3
State:
  Status: active
  Version: 5
---

## Summary

ANSWERS

## Meaning

Relate a Component Solution to its Component Declaration.
The Solution explains how the Component meets the Declaration's Contract.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def answers : Relation where
  name := "ANSWERS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Solution"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Structure Declaration//Component Declaration"] } }
  ]
  definition := .ssot

def answers_parent : ModelRelationFact :=
  relation_model_parent answers

end Anechoic.RelationModel
```
