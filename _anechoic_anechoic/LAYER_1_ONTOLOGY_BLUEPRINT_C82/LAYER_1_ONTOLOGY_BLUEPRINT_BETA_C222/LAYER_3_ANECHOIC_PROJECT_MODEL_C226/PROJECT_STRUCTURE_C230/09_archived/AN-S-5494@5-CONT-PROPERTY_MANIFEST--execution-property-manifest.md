---
Atom Family: SPEC
Atom ID: AN-S-5494
Concern:
  Subject: Execution
  Path: Component.Parameters
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5494@4
  - AN-S-5494@1
  - AN-S-5494@2
  - AN-S-5494@3
State:
  Status: archived
  Version: 5
---

## Summary

Execution Property Manifest

## Meaning

In-Process Components share a process. A Process Component owns a process.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def execution : PropertyManifest where
  property := ⟨"Execution"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Layer")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["In-Process", "Process"])
  }

end Component.Parameters

end Anechoic.Model
```
