---
Atom Family: SPEC
Atom ID: AN-S-5575
Concern:
  Subject: Path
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
  - AN-S-5575@6
  - AN-S-5575@5
  - AN-S-5575@4
  - AN-S-5575@1
  - AN-S-5575@2
  - AN-S-5575@3
State:
  Status: active
  Version: 7
---

## Summary

Git Worktree.Path Manifest

## Meaning

Path is the location of the Worktree.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_worktree_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def path : PropertyManifest where
  property := ⟨"Path"⟩
  authority := "SSOT"
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

end Anechoic.Model
```
