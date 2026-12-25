---
Atom Family: SPEC
Atom ID: AN-S-5667
Concern:
  Subject: Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure
  Relation: IS_CONTAINED_BY
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5667@5
  - AN-S-5667@4
  - AN-S-5667@1
  - AN-S-5667@2
  - AN-S-5667@3
State:
  Status: active
  Version: 6
---

## Summary

Package Model Declaration

## Meaning

A Package groups implementation or asset files in a folder.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_package_model_address_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_structure_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def package : Node where
  ref := ⟨package_model_address⟩
  properties := []
  authority := "SSOT"

def package_parent : ModelRelationFact :=
  ⟨package.ref.name, is_contained_by, realization_structure.ref.name⟩

end Anechoic.Model
```
