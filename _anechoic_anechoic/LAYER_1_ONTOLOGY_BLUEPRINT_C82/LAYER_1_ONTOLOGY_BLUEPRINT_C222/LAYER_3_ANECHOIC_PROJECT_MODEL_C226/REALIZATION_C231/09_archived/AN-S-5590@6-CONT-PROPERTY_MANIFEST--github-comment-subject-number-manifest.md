---
Atom Family: SPEC
Atom ID: AN-S-5590
Concern:
  Subject: Subject Number
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Comment
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5590@5
  - AN-S-5590@4
  - AN-S-5590@1
  - AN-S-5590@2
  - AN-S-5590@3
State:
  Status: archived
  Version: 6
---

## Summary

GitHub Comment.Subject Number Manifest

## Meaning

Subject Number identifies the issue or pull request within the repository.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_comment_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def subject_number : PropertyManifest where
  property := ⟨"Subject Number"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Kind"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

end Anechoic.Model
```
