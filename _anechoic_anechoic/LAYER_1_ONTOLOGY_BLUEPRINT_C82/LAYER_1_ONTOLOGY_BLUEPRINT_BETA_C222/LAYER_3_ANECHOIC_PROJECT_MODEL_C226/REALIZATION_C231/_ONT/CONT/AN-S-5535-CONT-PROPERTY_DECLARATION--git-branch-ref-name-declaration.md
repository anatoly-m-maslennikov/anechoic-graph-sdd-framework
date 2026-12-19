---
Atom Family: SPEC
Atom ID: AN-S-5535
Concern:
  Subject: Ref Name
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
  - AN-S-5535@6
  - AN-S-5535@5
  - AN-S-5535@4
  - AN-S-5535@1
  - AN-S-5535@2
  - AN-S-5535@3
State:
  Status: active
  Version: 7
---

## Summary

Git Branch.Ref Name Declaration

## Meaning

Ref Name is the full name of the Branch ref.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_branch_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def ref_name : PropertyDeclaration where
  property := ⟨"Ref Name"⟩
  authority := "SSOT"
  subject := .owned (.node git_branch.ref)
  after := some ⟨some git_branch.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Branch»

end Anechoic.Model
```
