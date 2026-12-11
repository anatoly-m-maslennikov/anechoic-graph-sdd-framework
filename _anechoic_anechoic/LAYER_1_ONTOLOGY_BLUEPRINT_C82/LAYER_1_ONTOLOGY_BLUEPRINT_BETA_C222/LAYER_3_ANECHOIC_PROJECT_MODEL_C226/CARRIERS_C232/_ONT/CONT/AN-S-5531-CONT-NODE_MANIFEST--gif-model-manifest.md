---
Atom Family: SPEC
Atom ID: AN-S-5531
Concern:
  Subject: GIF
  Path: Carrier/Filesystem/File//Asset File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5531@4
  - AN-S-5531@1
  - AN-S-5531@2
  - AN-S-5531@3
State:
  Status: active
  Version: 5
---

## Summary

GIF Model Manifest

## Meaning

A GIF File carries a raster image or animation.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_asset_file_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def gif_file : Node where
  ref := ⟨asset_file.ref.name ++ "//GIF"⟩
  properties := []
  authority := "SSOT"

def gif_file_parent : ModelRelationFact :=
  ⟨gif_file.ref.name, is_narrower_than, asset_file.ref.name⟩

end Anechoic.Model
```
