---
Atom Family: SPEC
Atom ID: AN-S-5661
Concern:
  Subject: Language
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5661@4
  - AN-S-5661@1
  - AN-S-5661@2
  - AN-S-5661@3
State:
  Status: archived
  Version: 5
---

## Summary

Language Property Manifest

## Meaning

Language identifies the source language of a Module.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_module_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.node module_node.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

end Anechoic.Model
```
