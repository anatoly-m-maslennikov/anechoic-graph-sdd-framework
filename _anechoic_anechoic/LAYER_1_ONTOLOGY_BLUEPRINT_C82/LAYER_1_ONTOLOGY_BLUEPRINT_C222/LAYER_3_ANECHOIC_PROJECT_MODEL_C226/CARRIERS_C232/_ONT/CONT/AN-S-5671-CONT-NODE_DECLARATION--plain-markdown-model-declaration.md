---
Atom Family: SPEC
Atom ID: AN-S-5671
Concern:
  Subject: Plain Markdown
  Path: Carrier/Filesystem/File//Asset File//Markdown
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5671@4
  - AN-S-5671@1
  - AN-S-5671@2
  - AN-S-5671@3
State:
  Status: active
  Version: 5
---

## Summary

Plain Markdown Model Declaration

## Meaning

Plain Markdown carries a Markdown body without YAML front matter.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_markdown_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def plain_markdown : Node where
  ref := ⟨markdown.ref.name ++ "//Plain Markdown"⟩
  properties := []
  authority := "SSOT"

def plain_markdown_parent : ModelRelationFact :=
  ⟨plain_markdown.ref.name, is_narrower_than, markdown.ref.name⟩

end Anechoic.Model
```
