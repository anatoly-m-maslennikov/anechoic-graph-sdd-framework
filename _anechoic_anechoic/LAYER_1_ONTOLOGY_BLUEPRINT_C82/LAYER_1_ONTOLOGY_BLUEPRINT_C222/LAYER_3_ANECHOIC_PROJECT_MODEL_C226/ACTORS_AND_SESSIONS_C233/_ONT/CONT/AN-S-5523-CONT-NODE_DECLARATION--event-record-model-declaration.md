---
Atom Family: SPEC
Atom ID: AN-S-5523
Concern:
  Subject: Event Record
  Path: Graph/Node//Artifact//SSOT//Recorded
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5523@4
  - AN-S-5523@1
  - AN-S-5523@2
  - AN-S-5523@3
State:
  Status: active
  Version: 5
---

## Summary

Event Record Model Declaration

## Meaning

An Event Record identifies an observed occurrence.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_declaration_recorded_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def event_record : Node where
  ref := ⟨recorded.ref.name ++ "//Event Record"⟩
  properties := ["ID", "Happened At", "Inserted At"]
  authority := "SSOT"

def event_record_parent : ModelRelationFact :=
  ⟨event_record.ref.name, is_narrower_than, recorded.ref.name⟩

end Anechoic.Model
```
