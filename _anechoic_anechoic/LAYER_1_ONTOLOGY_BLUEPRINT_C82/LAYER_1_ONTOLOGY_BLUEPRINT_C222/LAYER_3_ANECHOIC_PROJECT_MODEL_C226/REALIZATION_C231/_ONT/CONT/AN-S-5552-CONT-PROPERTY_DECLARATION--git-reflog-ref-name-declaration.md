---
Atom Family: SPEC
Atom ID: AN-S-5552
Concern:
  Subject: Ref Name
  Path: Graph/Node//Artifact//Git Artifact//Git Reflog
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5552@6
  - AN-S-5552@5
  - AN-S-5552@4
  - AN-S-5552@1
  - AN-S-5552@2
  - AN-S-5552@3
State:
  Status: active
  Version: 7
---

## Summary

Git Reflog.Ref Name Declaration

## Meaning

Ref Name identifies the recorded ref.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_reflog_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Reflog»

def ref_name : PropertyDeclaration where
  property := ⟨"Ref Name"⟩
  authority := "SSOT"
  subject := .owned (.node git_reflog.ref)
  after := some ⟨some git_reflog.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Reflog»

end Anechoic.Model
```
