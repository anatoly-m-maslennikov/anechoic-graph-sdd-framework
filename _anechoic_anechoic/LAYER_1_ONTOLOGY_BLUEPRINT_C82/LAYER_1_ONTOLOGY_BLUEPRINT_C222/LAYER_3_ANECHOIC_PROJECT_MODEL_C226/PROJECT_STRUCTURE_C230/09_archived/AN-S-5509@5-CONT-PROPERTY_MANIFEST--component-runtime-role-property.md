---
Atom Family: SPEC
Atom ID: AN-S-5509
Concern:
  Subject: Runtime Role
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
  - AN-S-5509@4
  - AN-S-5509@1
  - AN-S-5509@2
  - AN-S-5509@3
State:
  Status: archived
  Version: 5
---

## Summary

Component Runtime Role Property

## Meaning

The Root Runtime starts and manages the system's runtimes.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def runtime_role : PropertyManifest where
  property := ⟨"Runtime Role"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Execution")
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Root Runtime"])
  }

end Component.Parameters

end Anechoic.Model
```
