---
Atom Family: SPEC
Atom ID: AN-S-5665
Concern:
  Subject: Obligatoriness
  Path: Graph/Axis//Meta Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5665@4
  - AN-S-5665@3
  - AN-S-5665@1
  - AN-S-5665@2
State:
  Status: active
  Version: 5
---

## Summary

Obligatoriness Axis Declaration

## Meaning

Obligatoriness classifies an Axis as Mandatory or Optional.
It is an instance of Meta Axis and is itself Mandatory.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_general_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_meta_axis_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def axis_obligatoriness_values : List String := ["Mandatory", "Optional"]

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def axis_obligatoriness : AxisDeclaration where
  name := "Obligatoriness"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list axis_obligatoriness_values)
  applies_to := some [axis.parent_fact.source]

def axis_obligatoriness_parent : ModelRelationFact :=
  axis_model_parent axis_obligatoriness meta_axis.parent_fact.source

end Anechoic.Model
```
