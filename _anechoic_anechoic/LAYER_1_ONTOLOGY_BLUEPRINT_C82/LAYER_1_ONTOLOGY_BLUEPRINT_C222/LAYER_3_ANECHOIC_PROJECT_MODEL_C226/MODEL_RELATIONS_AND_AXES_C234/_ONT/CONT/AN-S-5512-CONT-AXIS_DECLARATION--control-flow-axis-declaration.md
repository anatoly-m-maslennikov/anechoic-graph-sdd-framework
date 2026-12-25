---
Atom Family: SPEC
Atom ID: AN-S-5512
Concern:
  Subject: Control Flow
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
  - AN-S-5512@5
  - AN-S-5512@4
  - AN-S-5512@1
  - AN-S-5512@2
  - AN-S-5512@3
State:
  Status: active
  Version: 6
---

## Summary

Control Flow Axis Declaration

## Meaning

Control Flow distinguishes declarative and imperative Nodes.
Its assignment is independent of other Axes.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_general_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def control_flow_axis : AxisDeclaration where
  name := "Control Flow"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["Declarative", "Imperative"])
  applies_to := some ["Graph/Node"]

def control_flow_parent : ModelRelationFact :=
  axis_model_parent control_flow_axis axis.parent_fact.source

end Anechoic.Model
```
