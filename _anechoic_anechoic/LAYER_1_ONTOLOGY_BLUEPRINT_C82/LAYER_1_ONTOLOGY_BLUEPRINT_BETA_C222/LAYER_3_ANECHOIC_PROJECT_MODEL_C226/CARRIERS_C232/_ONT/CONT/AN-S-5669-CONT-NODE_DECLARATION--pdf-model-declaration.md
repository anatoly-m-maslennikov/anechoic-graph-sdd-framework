---
Atom Family: SPEC
Atom ID: AN-S-5669
Concern:
  Subject: PDF
  Path: Carrier/Filesystem/File//Asset File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5669@4
  - AN-S-5669@1
  - AN-S-5669@2
  - AN-S-5669@3
State:
  Status: active
  Version: 5
---

## Summary

PDF Model Declaration

## Meaning

A PDF File carries a Portable Document Format document.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_asset_file_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def pdf_file : Node where
  ref := ⟨asset_file.ref.name ++ "//PDF"⟩
  properties := []
  authority := "SSOT"

def pdf_file_parent : ModelRelationFact :=
  ⟨pdf_file.ref.name, is_narrower_than, asset_file.ref.name⟩

end Anechoic.Model
```
