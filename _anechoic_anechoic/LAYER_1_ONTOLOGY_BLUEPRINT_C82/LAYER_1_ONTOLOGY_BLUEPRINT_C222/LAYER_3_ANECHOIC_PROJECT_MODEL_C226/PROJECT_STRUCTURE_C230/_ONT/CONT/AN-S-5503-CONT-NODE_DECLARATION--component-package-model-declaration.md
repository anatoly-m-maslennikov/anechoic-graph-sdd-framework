---
Atom Family: SPEC
Atom ID: AN-S-5503
Concern:
  Subject: Component Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure/Package//Programmatic Package
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5503@4
  - AN-S-5503@1
  - AN-S-5503@2
  - AN-S-5503@3
State:
  Status: active
  Version: 5
---

## Summary

Component Package Model Declaration

## Meaning

A Component Package groups implementation code owned by a Component.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_programmatic_package_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component_package : Node where
  ref := ⟨programmatic_package.ref.name ++ "//Component Package"⟩
  properties := []
  authority := "SSOT"

def component_package_parent : ModelRelationFact :=
  ⟨component_package.ref.name, is_narrower_than, programmatic_package.ref.name⟩

end Anechoic.Model
```
