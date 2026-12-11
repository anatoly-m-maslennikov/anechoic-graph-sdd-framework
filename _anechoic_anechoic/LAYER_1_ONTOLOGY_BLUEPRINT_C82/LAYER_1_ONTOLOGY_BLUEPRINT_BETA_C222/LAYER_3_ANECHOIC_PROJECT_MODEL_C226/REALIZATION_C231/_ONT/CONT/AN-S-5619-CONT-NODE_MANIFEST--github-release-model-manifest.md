---
Atom Family: SPEC
Atom ID: AN-S-5619
Concern:
  Subject: GitHub Release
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
  - AN-S-5619@4
  - AN-S-5619@1
  - AN-S-5619@2
  - AN-S-5619@3
State:
  Status: active
  Version: 5
---

## Summary

GitHub Release Model Manifest

## Meaning

A GitHub Release describes a publication based on a Git tag. [GitHub](https://docs.github.com/en/rest/releases/releases)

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

def github_release : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Release"⟩
  properties := ["ID", "Repository ID", "Tag Name", "Title", "Draft", "Prerelease", "Published At"]
  authority := "SSOT"

def github_release_parent : ModelRelationFact :=
  ⟨github_release.ref.name, is_narrower_than, github_artifact.ref.name⟩

end Anechoic.Model
```
