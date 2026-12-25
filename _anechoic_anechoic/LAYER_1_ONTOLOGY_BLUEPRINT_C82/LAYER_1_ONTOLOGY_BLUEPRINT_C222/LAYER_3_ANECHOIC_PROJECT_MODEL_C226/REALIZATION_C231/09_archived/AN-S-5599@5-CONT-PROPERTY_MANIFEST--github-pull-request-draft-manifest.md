---
Atom Family: SPEC
Atom ID: AN-S-5599
Concern:
  Subject: Draft
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5599@4
  - AN-S-5599@1
  - AN-S-5599@2
  - AN-S-5599@3
State:
  Status: archived
  Version: 5
---

## Summary

GitHub Pull Request.Draft Manifest

## Meaning

Draft records whether the item is a draft.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_pull_request_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def draft : PropertyManifest where
  property := ⟨"Draft"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["State"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

end Anechoic.Model
```
