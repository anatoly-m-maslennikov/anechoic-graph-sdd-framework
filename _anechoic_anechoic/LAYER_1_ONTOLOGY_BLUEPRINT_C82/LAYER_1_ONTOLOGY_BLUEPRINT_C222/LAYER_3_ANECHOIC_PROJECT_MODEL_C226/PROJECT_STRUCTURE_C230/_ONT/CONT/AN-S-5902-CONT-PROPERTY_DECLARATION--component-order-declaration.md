---
Atom Family: SPEC
Atom ID: AN-S-5902
Concern:
  Subject: Order
  Path: Component.Parameters
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
State:
  Status: active
  Version: 1
---

## Summary

Component Order Declaration

## Meaning

Order groups the required Ordered flag and its conditional Order Number.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_declaration_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def order : PropertyDeclaration where
  property := ⟨"Order"⟩
  authority := "SSOT"
  subject := .owned (.property Component.parameters.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Component.Parameters

end Anechoic.Model
```
