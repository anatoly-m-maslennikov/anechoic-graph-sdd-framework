---
Atom Family: SPEC
Atom ID: AN-S-5623
Concern:
  Subject: Tag Name
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5623@4
  - AN-S-5623@1
  - AN-S-5623@2
  - AN-S-5623@3
State:
  Status: archived
  Version: 5
---

## Summary

GitHub Release.Tag Name Manifest

## Meaning

Tag Name names the associated Git tag.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_release_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def tag_name : PropertyManifest where
  property := ⟨"Tag Name"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

end Anechoic.Model
```
