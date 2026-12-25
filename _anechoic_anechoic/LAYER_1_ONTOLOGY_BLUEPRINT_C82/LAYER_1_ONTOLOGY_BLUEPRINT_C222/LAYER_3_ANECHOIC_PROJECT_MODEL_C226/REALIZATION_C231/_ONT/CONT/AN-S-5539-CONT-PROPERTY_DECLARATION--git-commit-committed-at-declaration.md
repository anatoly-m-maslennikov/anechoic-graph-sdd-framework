---
Atom Family: SPEC
Atom ID: AN-S-5539
Concern:
  Subject: Committed At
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
  - AN-S-5539@7
  - AN-S-5539@6
  - AN-S-5539@5
  - AN-S-5539@4
  - AN-S-5539@1
  - AN-S-5539@2
  - AN-S-5539@3
State:
  Status: active
  Version: 8
---

## Summary

Git Commit.Committed At Declaration

## Meaning

Committed At is the timestamp recorded for the committer.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_commit_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def committed_at : PropertyDeclaration where
  property := ⟨"Committed At"⟩
  authority := "SSOT"
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Authored At"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some zoned_iso8601
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

end Anechoic.Model
```
