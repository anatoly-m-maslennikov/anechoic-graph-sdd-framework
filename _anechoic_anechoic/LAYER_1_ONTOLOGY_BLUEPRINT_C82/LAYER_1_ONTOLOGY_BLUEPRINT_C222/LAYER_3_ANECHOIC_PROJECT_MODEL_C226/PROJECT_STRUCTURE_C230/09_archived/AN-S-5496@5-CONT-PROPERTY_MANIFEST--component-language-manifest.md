---
Atom Family: SPEC
Atom ID: AN-S-5496
Concern:
  Subject: Language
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
  - AN-S-5496@4
  - AN-S-5496@1
  - AN-S-5496@2
  - AN-S-5496@3
State:
  Status: archived
  Version: 5
---

## Summary

Component Language Manifest

## Meaning

Language lists the implementation languages of a Component.
It accepts any language name. Components with no implementation can omit it.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Runtime Role")
  value := { format := String, cardinality := ⟨1, none⟩, authority := some "SSOT" }

end Component.Parameters

end Anechoic.Model
```
