---
Atom Family: SPEC
Atom ID: AN-S-5572
Concern:
  Subject: Head Commit ID
  Path: Graph/Node//Artifact//Git Artifact//Git Worktree
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5572@4
  - AN-S-5572@1
  - AN-S-5572@2
  - AN-S-5572@3
State:
  Status: archived
  Version: 5
---

## Summary

Git Worktree.Head Commit ID Manifest

## Meaning

Head Commit ID identifies the commit resolved by HEAD when available.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_manifest_git_object_id_format_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_worktree_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_commit_id : PropertyManifest where
  property := ⟨"Head Commit ID"⟩
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Head Ref"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

end Anechoic.Model
```
