---
Atom Family: SPEC
Atom ID: AN-S-5545
Concern:
  Subject: Tree ID
  Path: Graph/Node//Artifact//Git Artifact//Git Commit
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5545@6
  - AN-S-5545@5
  - AN-S-5545@4
  - AN-S-5545@1
  - AN-S-5545@2
  - AN-S-5545@3
State:
  Status: active
  Version: 7
---

## Summary

Git Commit.Tree ID Declaration

## Meaning

Tree ID identifies the root snapshot of this commit.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_commit_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_git_object_id_format_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def tree_id : PropertyDeclaration where
  property := ⟨"Tree ID"⟩
  authority := "SSOT"
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Object ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

end Anechoic.Model
```
