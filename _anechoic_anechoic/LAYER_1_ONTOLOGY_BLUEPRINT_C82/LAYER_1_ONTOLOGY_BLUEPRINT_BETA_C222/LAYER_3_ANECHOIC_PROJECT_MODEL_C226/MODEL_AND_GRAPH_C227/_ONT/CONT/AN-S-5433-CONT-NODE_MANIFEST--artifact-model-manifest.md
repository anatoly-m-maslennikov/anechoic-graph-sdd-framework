---
Atom Family: SPEC
Atom ID: AN-S-5433
Concern:
  Subject: Artifact
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5433@4
  - AN-S-5433@1
  - AN-S-5433@2
  - AN-S-5433@3
State:
  Status: active
  Version: 5
---

## Summary

Artifact Model Manifest

## Meaning

An Artifact carries content or structure.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def artifact : Node where
  ref := ⟨node_parent.source ++ "//Artifact"⟩
  properties := []
  authority := "SSOT"

def artifact_parent : ModelRelationFact :=
  ⟨artifact.ref.name, is_narrower_than, node_parent.source⟩

end Anechoic.Model
```
