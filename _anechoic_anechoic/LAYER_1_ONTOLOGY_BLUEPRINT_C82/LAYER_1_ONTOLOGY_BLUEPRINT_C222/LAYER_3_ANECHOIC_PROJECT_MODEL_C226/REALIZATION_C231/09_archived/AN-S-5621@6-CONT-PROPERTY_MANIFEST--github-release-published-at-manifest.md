---
Atom Family: SPEC
Atom ID: AN-S-5621
Concern:
  Subject: Published At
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
  - AN-S-5621@5
  - AN-S-5621@4
  - AN-S-5621@1
  - AN-S-5621@2
  - AN-S-5621@3
State:
  Status: archived
  Version: 6
---

## Summary

GitHub Release.Published At Manifest

## Meaning

Published At records when publication occurred.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_release_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def published_at : PropertyManifest where
  property := ⟨"Published At"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Prerelease"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some zoned_iso8601
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

end Anechoic.Model
```
