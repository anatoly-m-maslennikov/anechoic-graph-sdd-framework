---
Atom Family: SPEC
Atom ID: AN-S-5558
Concern:
  Subject: Remote Name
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
  - AN-S-5558@6
  - AN-S-5558@5
  - AN-S-5558@4
  - AN-S-5558@1
  - AN-S-5558@2
  - AN-S-5558@3
State:
  Status: active
  Version: 7
---

## Summary

Git Remote-tracking Ref.Remote Name Declaration

## Meaning

Remote Name identifies the configured remote.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_remote_tracking_ref_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def remote_name : PropertyDeclaration where
  property := ⟨"Remote Name"⟩
  authority := "SSOT"
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

end Anechoic.Model
```
