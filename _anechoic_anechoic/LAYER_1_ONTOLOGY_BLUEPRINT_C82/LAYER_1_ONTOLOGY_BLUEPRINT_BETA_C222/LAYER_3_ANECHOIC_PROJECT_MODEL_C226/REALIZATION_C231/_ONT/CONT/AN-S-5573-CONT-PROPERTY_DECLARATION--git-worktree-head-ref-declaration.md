---
Atom Family: SPEC
Atom ID: AN-S-5573
Concern:
  Subject: Head Ref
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
  - AN-S-5573@6
  - AN-S-5573@5
  - AN-S-5573@4
  - AN-S-5573@1
  - AN-S-5573@2
  - AN-S-5573@3
State:
  Status: active
  Version: 7
---

## Summary

Git Worktree.Head Ref Declaration

## Meaning

Head Ref records the symbolic target of HEAD, including an unborn branch.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_worktree_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_ref : PropertyDeclaration where
  property := ⟨"Head Ref"⟩
  authority := "SSOT"
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Path"]⟩
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

end Anechoic.Model
```
