---
Atom Family: SPEC
Atom ID: AN-S-5555
Concern:
  Subject: Commit ID
  Path: Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5555@4
  - AN-S-5555@1
  - AN-S-5555@2
  - AN-S-5555@3
State:
  Status: archived
  Version: 5
---

## Summary

Git Remote-tracking Ref.Commit ID Manifest

## Meaning

Commit ID identifies the Git commit.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_manifest_git_object_id_format_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_remote_tracking_ref_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

end Anechoic.Model
```
