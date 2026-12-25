---
Atom Family: SPEC
Atom ID: AN-S-5557
Concern:
  Subject: Ref Name
  Path: Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5557@6
  - AN-S-5557@5
  - AN-S-5557@4
  - AN-S-5557@1
  - AN-S-5557@2
  - AN-S-5557@3
State:
  Status: active
  Version: 7
---

## Summary

Git Remote-tracking Ref.Ref Name Declaration

## Meaning

Ref Name is the full local remote-tracking ref name.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_remote_tracking_ref_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def ref_name : PropertyDeclaration where
  property := ⟨"Ref Name"⟩
  authority := "SSOT"
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Remote Name"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

end Anechoic.Model
```
