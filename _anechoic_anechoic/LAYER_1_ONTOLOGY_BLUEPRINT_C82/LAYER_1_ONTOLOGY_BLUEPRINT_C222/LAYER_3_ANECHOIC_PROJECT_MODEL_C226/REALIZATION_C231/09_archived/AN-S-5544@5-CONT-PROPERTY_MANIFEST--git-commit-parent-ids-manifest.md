---
Atom Family: SPEC
Atom ID: AN-S-5544
Concern:
  Subject: Parent IDs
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
  - AN-S-5544@4
  - AN-S-5544@1
  - AN-S-5544@2
  - AN-S-5544@3
State:
  Status: archived
  Version: 5
---

## Summary

Git Commit.Parent IDs Manifest

## Meaning

Parent IDs identify the parent commits in order. A root commit has zero parents.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_commit_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_manifest_git_object_id_format_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def parent_ids : PropertyManifest where
  property := ⟨"Parent IDs"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Tree ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := ⟨0, none⟩
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

end Anechoic.Model
```
