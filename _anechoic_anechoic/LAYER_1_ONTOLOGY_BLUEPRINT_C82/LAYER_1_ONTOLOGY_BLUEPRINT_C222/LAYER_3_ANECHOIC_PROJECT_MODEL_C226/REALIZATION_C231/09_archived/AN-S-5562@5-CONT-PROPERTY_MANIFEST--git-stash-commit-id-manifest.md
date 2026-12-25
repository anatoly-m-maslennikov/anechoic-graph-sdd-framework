---
Atom Family: SPEC
Atom ID: AN-S-5562
Concern:
  Subject: Commit ID
  Path: Graph/Node//Artifact//Git Artifact//Git Stash
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5562@4
  - AN-S-5562@1
  - AN-S-5562@2
  - AN-S-5562@3
State:
  Status: archived
  Version: 5
---

## Summary

Git Stash.Commit ID Manifest

## Meaning

Commit ID identifies the Git commit.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_manifest_git_object_id_format_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_stash_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Selector"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Stash»

end Anechoic.Model
```
