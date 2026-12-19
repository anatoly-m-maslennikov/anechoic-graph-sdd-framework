---
Atom Family: SPEC
Atom ID: AN-S-5572
Concern:
  Subject: Head Commit ID
  Path: Graph/Node//Artifact//Git Artifact//Git Worktree
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5572@6
  - AN-S-5572@5
  - AN-S-5572@4
  - AN-S-5572@1
  - AN-S-5572@2
  - AN-S-5572@3
State:
  Status: active
  Version: 7
---

## Summary

Git Worktree.Head Commit ID Declaration

## Meaning

Head Commit ID identifies the commit resolved by HEAD when available.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_git_object_id_format_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_worktree_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_commit_id : PropertyDeclaration where
  property := ⟨"Head Commit ID"⟩
  authority := "SSOT"
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Head Ref"]⟩
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

end Anechoic.Model
```
