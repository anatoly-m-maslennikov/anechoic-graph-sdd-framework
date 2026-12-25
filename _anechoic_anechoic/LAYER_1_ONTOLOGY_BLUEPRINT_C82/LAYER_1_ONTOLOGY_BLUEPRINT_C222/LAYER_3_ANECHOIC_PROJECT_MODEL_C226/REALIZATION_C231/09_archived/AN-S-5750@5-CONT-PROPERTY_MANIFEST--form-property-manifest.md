---
Atom Family: SPEC
Atom ID: AN-S-5750
Concern:
  Subject: Form
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5750@4
  - AN-S-5750@1
  - AN-S-5750@2
  - AN-S-5750@3
State:
  Status: archived
  Version: 5
---

## Summary

Form Property Manifest

## Meaning

Form distinguishes a class, function, or method.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_unit_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»

def form : PropertyManifest where
  property := ⟨"Form"⟩
  subject := .owned (.node unit.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["class", "function", "method"])
  }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»

end Anechoic.Model
```
