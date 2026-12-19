---
Atom Family: SPEC
Atom ID: AN-S-5533
Concern:
  Subject: Commit ID
  Path: Graph/Node//Artifact//Git Artifact//Git Branch
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5533@6
  - AN-S-5533@5
  - AN-S-5533@4
  - AN-S-5533@1
  - AN-S-5533@2
  - AN-S-5533@3
State:
  Status: active
  Version: 7
---

## Summary

Git Branch.Commit ID Declaration

## Meaning

Commit ID identifies the Git commit.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_branch_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_git_object_id_format_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def commit_id : PropertyDeclaration where
  property := ⟨"Commit ID"⟩
  authority := "SSOT"
  subject := .owned (.node git_branch.ref)
  after := some ⟨some git_branch.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Branch»

end Anechoic.Model
```
