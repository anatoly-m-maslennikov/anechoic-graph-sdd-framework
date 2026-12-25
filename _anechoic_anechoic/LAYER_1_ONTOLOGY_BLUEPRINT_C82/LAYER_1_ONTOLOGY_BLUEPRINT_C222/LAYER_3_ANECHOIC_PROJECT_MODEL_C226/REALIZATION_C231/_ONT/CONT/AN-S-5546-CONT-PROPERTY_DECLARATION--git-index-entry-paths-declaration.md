---
Atom Family: SPEC
Atom ID: AN-S-5546
Concern:
  Subject: Entry Paths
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
  - AN-S-5546@6
  - AN-S-5546@5
  - AN-S-5546@4
  - AN-S-5546@1
  - AN-S-5546@2
  - AN-S-5546@3
State:
  Status: active
  Version: 7
---

## Summary

Git Index.Entry Paths Declaration

## Meaning

Entry Paths list the paths observed in the Index, including paths that have no staged change.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_index_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def entry_paths : PropertyDeclaration where
  property := ⟨"Entry Paths"⟩
  authority := "SSOT"
  subject := .owned (.node git_index.ref)
  after := some ⟨some git_index.ref, ["Worktree Path"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := ⟨0, none⟩ }

end «Graph/Node//Artifact//Git Artifact//Git Index»

end Anechoic.Model
```
