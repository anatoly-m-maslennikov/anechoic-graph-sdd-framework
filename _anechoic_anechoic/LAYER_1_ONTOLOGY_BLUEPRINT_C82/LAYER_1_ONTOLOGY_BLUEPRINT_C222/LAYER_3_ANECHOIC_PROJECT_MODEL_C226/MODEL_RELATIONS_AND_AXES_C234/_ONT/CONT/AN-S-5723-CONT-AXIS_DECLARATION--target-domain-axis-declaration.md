---
Atom Family: SPEC
Atom ID: AN-S-5723
Concern:
  Subject: Target Domain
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
  - AN-S-5723@5
  - AN-S-5723@4
  - AN-S-5723@1
  - AN-S-5723@2
  - AN-S-5723@3
State:
  Status: active
  Version: 6
---

## Summary

Target Domain Axis Declaration

## Meaning

The target of an allowed Relation pair takes one domain from its declared alternatives.
The other endpoint has its own domain in the same pair.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_general_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def target_domain_axis : AxisDeclaration where
  name := "Target Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.target.axis_subject]

def target_domain_parent : ModelRelationFact :=
  axis_model_parent target_domain_axis axis.parent_fact.source

end Anechoic.Model
```
