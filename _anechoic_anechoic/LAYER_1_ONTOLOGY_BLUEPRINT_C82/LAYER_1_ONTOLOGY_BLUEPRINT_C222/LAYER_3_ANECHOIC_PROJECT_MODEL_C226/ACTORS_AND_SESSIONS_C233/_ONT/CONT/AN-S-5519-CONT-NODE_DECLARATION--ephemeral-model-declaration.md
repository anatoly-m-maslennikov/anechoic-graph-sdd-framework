---
Atom Family: SPEC
Atom ID: AN-S-5519
Concern:
  Subject: Ephemeral
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5519@4
  - AN-S-5519@1
  - AN-S-5519@2
  - AN-S-5519@3
State:
  Status: active
  Version: 5
---

## Summary

Ephemeral Model Declaration

## Meaning

An Ephemeral Node represents state held for ongoing work.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ephemeral : Node where
  ref := ⟨node_parent.source ++ "//Ephemeral"⟩
  properties := []
  authority := "SSOT"

def ephemeral_parent : ModelRelationFact :=
  ⟨ephemeral.ref.name, is_narrower_than, node_parent.source⟩

end Anechoic.Model
```
