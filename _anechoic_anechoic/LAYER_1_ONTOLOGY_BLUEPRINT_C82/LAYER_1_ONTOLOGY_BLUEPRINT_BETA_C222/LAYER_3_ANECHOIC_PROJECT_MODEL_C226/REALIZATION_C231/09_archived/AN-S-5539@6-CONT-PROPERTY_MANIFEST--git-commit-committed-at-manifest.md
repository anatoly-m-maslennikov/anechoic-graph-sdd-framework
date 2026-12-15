---
Atom Family: SPEC
Atom ID: AN-S-5539
Concern:
  Subject: Committed At
  Path: Graph/Node//Artifact//Git Artifact//Git Commit
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5539@5
  - AN-S-5539@4
  - AN-S-5539@1
  - AN-S-5539@2
  - AN-S-5539@3
State:
  Status: archived
  Version: 6
---

## Summary

Git Commit.Committed At Manifest

## Meaning

Committed At is the timestamp recorded for the committer.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_commit_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def committed_at : PropertyManifest where
  property := ⟨"Committed At"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Authored At"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some zoned_iso8601
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

end Anechoic.Model
```
