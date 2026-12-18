---
Atom Family: SPEC
Atom ID: AN-S-5902
Concern:
  Subject: Order
  Path: Component.Parameters
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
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

Component Order Manifest

## Meaning

Order groups the required Ordered flag and its conditional Order Number.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def order : PropertyManifest where
  property := ⟨"Order"⟩
  authority := "SSOT"
  subject := .owned (.property Component.parameters.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Component.Parameters

end Anechoic.Model
```
