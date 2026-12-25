---
Atom Family: SPEC
Atom ID: AN-S-5682
Concern:
  Subject: Project Realization
  Path: Graph/Node//Artifact//SSOT//Realization/Structure/Package
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5682@4
  - AN-S-5682@1
  - AN-S-5682@2
  - AN-S-5682@3
State:
  Status: active
  Version: 5
---

## Summary

Project Realization Model Declaration

## Meaning

A Project Realization groups the implementation of a Project.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_package_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def project_realization : Node where
  ref := ⟨package.ref.name ++ "//Project Realization"⟩
  properties := []
  authority := "SSOT"

def project_realization_parent : ModelRelationFact :=
  ⟨project_realization.ref.name, is_narrower_than, package.ref.name⟩

end Anechoic.Model
```
