---
Atom Family: SPEC
Atom ID: AN-S-5576
Concern:
  Subject: Repository Location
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
  - AN-S-5576@6
  - AN-S-5576@5
  - AN-S-5576@4
  - AN-S-5576@1
  - AN-S-5576@2
  - AN-S-5576@3
State:
  Status: active
  Version: 7
---

## Summary

Git Worktree.Repository Location Declaration

## Meaning

Repository Location identifies the relevant local repository or remote address.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_worktree_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def repository_location : PropertyDeclaration where
  property := ⟨"Repository Location"⟩
  authority := "SSOT"
  subject := .owned (.node git_worktree.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

end Anechoic.Model
```
