---
Atom Family: SPEC
Atom ID: AN-S-5631
Concern:
  Subject: State
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Review
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5631@4
  - AN-S-5631@1
  - AN-S-5631@2
  - AN-S-5631@3
State:
  Status: archived
  Version: 5
---

## Summary

GitHub Review.State Manifest

## Meaning

State is the reported Review state.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_review_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Pull Request Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

end Anechoic.Model
```
