---
Atom Family: SPEC
Atom ID: AN-S-5486
Concern:
  Subject: Authority
  Path: Graph/Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5486@5
  - AN-S-5486@4
  - AN-S-5486@3
  - AN-S-5486@1
  - AN-S-5486@2
State:
  Status: active
  Version: 6
---

## Summary

Authority Axis Declaration

## Meaning

Authority distinguishes SSOT from Derived.
The Axis uses the closed Authority values declared by the Axis base.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_general_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_axis_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def authority_values : List String := ["SSOT", "Derived"]

end Anechoic.RelationModel

namespace Anechoic.Model
open Anechoic.RelationModel

def authority_axis : AxisDeclaration where
  name := "Authority"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list authority_values)

def authority_parent : ModelRelationFact :=
  axis_model_parent authority_axis axis.parent_fact.source

end Anechoic.Model
```
