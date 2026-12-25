---
Atom Family: SPEC
Atom ID: AN-S-5585
Concern:
  Subject: Body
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
  - AN-S-5585@4
  - AN-S-5585@1
  - AN-S-5585@2
  - AN-S-5585@3
State:
  Status: archived
  Version: 5
---

## Summary

GitHub Comment.Body Manifest

## Meaning

Body carries the comment text.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_comment_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Subject Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

end Anechoic.Model
```
