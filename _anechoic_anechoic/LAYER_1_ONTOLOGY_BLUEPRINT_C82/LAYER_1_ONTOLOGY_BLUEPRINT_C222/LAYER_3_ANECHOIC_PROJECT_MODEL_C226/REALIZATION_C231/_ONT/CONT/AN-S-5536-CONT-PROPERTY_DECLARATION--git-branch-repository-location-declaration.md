---
Atom Family: SPEC
Atom ID: AN-S-5536
Concern:
  Subject: Repository Location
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
  - AN-S-5536@6
  - AN-S-5536@5
  - AN-S-5536@4
  - AN-S-5536@1
  - AN-S-5536@2
  - AN-S-5536@3
State:
  Status: active
  Version: 7
---

## Summary

Git Branch.Repository Location Declaration

## Meaning

Repository Location identifies the relevant local repository or remote address.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_branch_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def repository_location : PropertyDeclaration where
  property := ⟨"Repository Location"⟩
  authority := "SSOT"
  subject := .owned (.node git_branch.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Branch»

end Anechoic.Model
```
