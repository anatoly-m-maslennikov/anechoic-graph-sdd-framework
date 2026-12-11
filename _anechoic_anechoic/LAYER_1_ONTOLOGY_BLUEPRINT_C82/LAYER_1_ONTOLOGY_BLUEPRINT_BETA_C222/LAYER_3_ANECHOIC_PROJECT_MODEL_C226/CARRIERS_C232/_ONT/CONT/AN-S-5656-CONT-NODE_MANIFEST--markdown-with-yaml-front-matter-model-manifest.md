---
Atom Family: SPEC
Atom ID: AN-S-5656
Concern:
  Subject: Markdown with YAML Front Matter
  Path: Carrier/Filesystem/File//Asset File//Markdown
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5656@4
  - AN-S-5656@1
  - AN-S-5656@2
  - AN-S-5656@3
State:
  Status: active
  Version: 5
---

## Summary

Markdown with YAML Front Matter Model Manifest

## Meaning

Markdown with YAML Front Matter carries YAML metadata before the Markdown body.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_markdown_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def markdown_yaml_front_matter : Node where
  ref := ⟨markdown.ref.name ++ "//Markdown with YAML Front Matter"⟩
  properties := []
  authority := "SSOT"

def markdown_yaml_front_matter_parent : ModelRelationFact :=
  ⟨markdown_yaml_front_matter.ref.name, is_narrower_than, markdown.ref.name⟩

end Anechoic.Model
```
