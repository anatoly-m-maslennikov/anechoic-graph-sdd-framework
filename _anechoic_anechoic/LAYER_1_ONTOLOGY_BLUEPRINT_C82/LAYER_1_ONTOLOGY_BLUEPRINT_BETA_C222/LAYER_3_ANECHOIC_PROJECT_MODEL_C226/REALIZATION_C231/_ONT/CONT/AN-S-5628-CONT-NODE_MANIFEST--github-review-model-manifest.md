---
Atom Family: SPEC
Atom ID: AN-S-5628
Concern:
  Subject: GitHub Review
  Path: Graph/Node//Artifact//GitHub Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5628@4
  - AN-S-5628@1
  - AN-S-5628@2
  - AN-S-5628@3
State:
  Status: active
  Version: 5
---

## Summary

GitHub Review Model Manifest

## Meaning

A GitHub Review records a review decision and optional feedback on a pull request. [GitHub](https://docs.github.com/en/rest/pulls/reviews)

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_artifact_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def github_review : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Review"⟩
  properties := ["ID", "Repository ID", "Pull Request Number", "State", "Commit ID", "Body"]
  authority := "SSOT"

def github_review_parent : ModelRelationFact :=
  ⟨github_review.ref.name, is_narrower_than, github_artifact.ref.name⟩

end Anechoic.Model
```
