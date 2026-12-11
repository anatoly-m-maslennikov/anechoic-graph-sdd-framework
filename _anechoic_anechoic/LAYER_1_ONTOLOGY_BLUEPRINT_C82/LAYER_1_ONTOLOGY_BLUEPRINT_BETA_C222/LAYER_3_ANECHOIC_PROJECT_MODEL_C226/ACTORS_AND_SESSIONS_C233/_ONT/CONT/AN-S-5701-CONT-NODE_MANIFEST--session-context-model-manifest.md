---
Atom Family: SPEC
Atom ID: AN-S-5701
Concern:
  Subject: Session Context
  Path: Graph/Node//Ephemeral
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5701@4
  - AN-S-5701@1
  - AN-S-5701@2
  - AN-S-5701@3
State:
  Status: active
  Version: 5
---

## Summary

Session Context Model Manifest

## Meaning

Session Context describes a live session. Its Properties are optional.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_manifest_ephemeral_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def session_context : Node where
  ref := ⟨ephemeral.ref.name ++ "//Session Context"⟩
  properties := ["Session ID", "Project Folder", "LLM Provider", "Harness", "Created At", "Last Updated"]
  authority := "SSOT"

def session_context_parent : ModelRelationFact :=
  ⟨session_context.ref.name, is_narrower_than, ephemeral.ref.name⟩

end Anechoic.Model
```
