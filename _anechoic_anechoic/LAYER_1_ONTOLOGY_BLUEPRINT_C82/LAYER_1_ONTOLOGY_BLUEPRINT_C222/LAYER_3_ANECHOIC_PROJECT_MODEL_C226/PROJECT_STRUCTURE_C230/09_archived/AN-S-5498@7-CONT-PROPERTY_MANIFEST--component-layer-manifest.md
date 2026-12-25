---
Atom Family: SPEC
Atom ID: AN-S-5498
Concern:
  Subject: Layer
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
  - AN-S-5498@6
  - AN-S-5498@5
  - AN-S-5498@4
  - AN-S-5498@1
  - AN-S-5498@2
  - AN-S-5498@3
State:
  Status: archived
  Version: 7
---

## Summary

Component Layer Manifest

## Meaning

Layer is the integer position of an ordered Component among its siblings.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def layer : PropertyManifest where
  property := ⟨"Layer"⟩
  authority := "SSOT"
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Ordering")
  value := { format := Int, cardinality := exactly 1 }

end Component.Parameters

end Anechoic.Model
```
