---
Atom Family: SPEC
Atom ID: AN-S-5601
Concern:
  Subject: Head Commit ID
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5601@6
  - AN-S-5601@5
  - AN-S-5601@4
  - AN-S-5601@1
  - AN-S-5601@2
  - AN-S-5601@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Pull Request.Head Commit ID Declaration

## Meaning

Head Commit ID identifies the current head commit.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_git_object_id_format_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_pull_request_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_commit_id : PropertyDeclaration where
  property := ⟨"Head Commit ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Head Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

end Anechoic.Model
```
