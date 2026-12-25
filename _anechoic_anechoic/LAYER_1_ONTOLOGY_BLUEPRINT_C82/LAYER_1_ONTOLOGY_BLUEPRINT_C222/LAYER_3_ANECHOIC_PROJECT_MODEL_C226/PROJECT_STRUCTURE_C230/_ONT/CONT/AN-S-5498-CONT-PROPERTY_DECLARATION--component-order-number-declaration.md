---
Atom Family: SPEC
Atom ID: AN-S-5498
Concern:
  Subject: Order Number
  Path: Component.Parameters.Order
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5498@7
  - AN-S-5498@6
  - AN-S-5498@5
  - AN-S-5498@4
  - AN-S-5498@1
  - AN-S-5498@2
  - AN-S-5498@3
State:
  Status: active
  Version: 8
---

## Summary

Component Order Number Declaration

## Meaning

Order Number gives an ordered Component’s integer position among its siblings.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_declaration_component_order_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters.Order

def order_number : PropertyDeclaration where
  property := ⟨"Order Number"⟩
  authority := "SSOT"
  subject := .owned (.property order.ref)
  after := some (order.ref.child "Ordered")
  value := { format := Int, cardinality := exactly 1 }

end Component.Parameters.Order

end Anechoic.Model
```
