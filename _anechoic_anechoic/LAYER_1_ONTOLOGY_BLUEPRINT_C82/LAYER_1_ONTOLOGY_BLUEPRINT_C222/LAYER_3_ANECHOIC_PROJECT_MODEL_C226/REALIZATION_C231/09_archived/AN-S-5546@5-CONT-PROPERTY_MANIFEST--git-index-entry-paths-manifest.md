---
Atom Family: SPEC
Atom ID: AN-S-5546
Concern:
  Subject: Entry Paths
  Path: Graph/Node//Artifact//Git Artifact//Git Index
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5546@4
  - AN-S-5546@1
  - AN-S-5546@2
  - AN-S-5546@3
State:
  Status: archived
  Version: 5
---

## Summary

Git Index.Entry Paths Manifest

## Meaning

Entry Paths list the paths observed in the Index, including paths that have no staged change.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_index_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def entry_paths : PropertyManifest where
  property := ⟨"Entry Paths"⟩
  subject := .owned (.node git_index.ref)
  after := some ⟨some git_index.ref, ["Worktree Path"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := ⟨0, none⟩, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»

end Anechoic.Model
```
