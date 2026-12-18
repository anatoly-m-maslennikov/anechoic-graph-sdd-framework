---
Atom Family: SPEC
Atom ID: AN-S-5502
Concern:
  Subject: Ordered
  Path: Component.Parameters.Order
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5502@7
  - AN-S-5502@6
  - AN-S-5502@5
  - AN-S-5502@4
  - AN-S-5502@1
  - AN-S-5502@2
  - AN-S-5502@3
State:
  Status: active
  Version: 8
---

## Summary

Component Ordered Manifest

## Meaning

Ordered is a mandatory Boolean that declares whether the Component participates in sibling order.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_order_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters.Order

def ordered : PropertyManifest where
  property := ⟨"Ordered"⟩
  authority := "SSOT"
  subject := .owned (.property order.ref)
  cardinality := exactly 1
  value := {
    format := Bool
    cardinality := exactly 1
    rule := some (.closed_list [false, true])
  }

end Component.Parameters.Order

end Anechoic.Model
```
