---
Atom Family: SPEC
Atom ID: AN-S-5747
Concern:
  Subject: Transitive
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
  - AN-S-5747@5
  - AN-S-5747@4
  - AN-S-5747@1
  - AN-S-5747@2
  - AN-S-5747@3
State:
  Status: active
  Version: 6
---

## Summary

Transitive Axis Declaration

## Meaning

Transitive records whether a Relation is transitive.
Its assignment is independent of other Axes.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_general_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def transitive_axis : AxisDeclaration where
  name := "Transitive"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def transitive_parent : ModelRelationFact :=
  axis_model_parent transitive_axis axis.parent_fact.source

end Anechoic.Model
```
