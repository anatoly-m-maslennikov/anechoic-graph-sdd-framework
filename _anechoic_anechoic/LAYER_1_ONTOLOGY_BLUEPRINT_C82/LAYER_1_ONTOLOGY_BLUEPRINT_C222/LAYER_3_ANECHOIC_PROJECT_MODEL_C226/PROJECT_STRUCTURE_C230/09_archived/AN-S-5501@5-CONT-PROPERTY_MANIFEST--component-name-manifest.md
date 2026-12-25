---
Atom Family: SPEC
Atom ID: AN-S-5501
Concern:
  Subject: Name
  Path: Component
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5501@4
  - AN-S-5501@1
  - AN-S-5501@2
  - AN-S-5501@3
State:
  Status: archived
  Version: 5
---

## Summary

Component Name Manifest

## Meaning

A Component has one display name.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.node_manifest_component_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun (text : String) => text.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component

end Anechoic.Model
```
