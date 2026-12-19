---
Atom Family: SPEC
Atom ID: AN-S-5549
Concern:
  Subject: Worktree Path
  Path: Graph/Node//Artifact//Git Artifact//Git Index
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5549@6
  - AN-S-5549@5
  - AN-S-5549@4
  - AN-S-5549@1
  - AN-S-5549@2
  - AN-S-5549@3
State:
  Status: active
  Version: 7
---

## Summary

Git Index.Worktree Path Declaration

## Meaning

Worktree Path identifies the Worktree whose Index this is.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_index_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def worktree_path : PropertyDeclaration where
  property := ⟨"Worktree Path"⟩
  authority := "SSOT"
  subject := .owned (.node git_index.ref)
  after := some ⟨some git_index.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Index»

end Anechoic.Model
```
