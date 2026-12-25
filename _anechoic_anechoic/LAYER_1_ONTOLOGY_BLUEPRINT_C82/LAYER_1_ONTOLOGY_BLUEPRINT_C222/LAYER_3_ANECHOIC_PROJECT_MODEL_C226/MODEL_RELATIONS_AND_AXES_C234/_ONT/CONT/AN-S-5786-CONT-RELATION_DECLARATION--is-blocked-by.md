---
Atom Family: SPEC
Atom ID: AN-S-5786
Concern:
  Subject: IS_BLOCKED_BY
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
  - AN-S-5786@4
  - AN-S-5786@1
  - AN-S-5786@2
  - AN-S-5786@3
State:
  Status: active
  Version: 5
---

## Summary

IS_BLOCKED_BY

## Meaning

Relate a Ticket Atom to the Ticket Atom that blocks it.
Name the blocking Ticket by its stable Atom ID.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_blocked_by : Relation where
  name := "IS_BLOCKED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"], reference_form := some "base_atom_id" } }
  ]
  definition := .ssot
  acyclic := true

def is_blocked_by_parent : ModelRelationFact :=
  relation_model_parent is_blocked_by

end Anechoic.RelationModel
```
