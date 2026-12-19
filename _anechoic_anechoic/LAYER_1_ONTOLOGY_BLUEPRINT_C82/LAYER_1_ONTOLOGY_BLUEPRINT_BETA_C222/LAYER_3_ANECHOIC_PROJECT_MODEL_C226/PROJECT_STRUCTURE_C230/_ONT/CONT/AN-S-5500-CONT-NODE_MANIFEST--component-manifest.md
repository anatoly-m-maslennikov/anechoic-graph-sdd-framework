---
Atom Family: SPEC
Atom ID: AN-S-5500
Concern:
  Subject: Component
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5500@4
  - AN-S-5500@1
  - AN-S-5500@2
  - AN-S-5500@3
State:
  Status: active
  Version: 5
---

## Summary

Component Manifest

## Meaning

A Component has identity, a direct Parent, Parameters, and Relations.
It may declare Endpoints and Schemas directly. It contains Packages,
which may declare their own Endpoints and Schemas.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_property_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component : Node where
  ref := ⟨"Component"⟩
  properties := ["ID", "Name", "Parent", "Parameters", "Relations"]
  authority := "SSOT"

def component_parent : ModelRelationFact :=
  ⟨component.ref.name, is_narrower_than, node_parent.source⟩

def component_property_relations : List ModelRelationFact :=
  component.properties.map fun name =>
    ⟨name, is_property_of, component.ref.name⟩

end Anechoic.Model
```
