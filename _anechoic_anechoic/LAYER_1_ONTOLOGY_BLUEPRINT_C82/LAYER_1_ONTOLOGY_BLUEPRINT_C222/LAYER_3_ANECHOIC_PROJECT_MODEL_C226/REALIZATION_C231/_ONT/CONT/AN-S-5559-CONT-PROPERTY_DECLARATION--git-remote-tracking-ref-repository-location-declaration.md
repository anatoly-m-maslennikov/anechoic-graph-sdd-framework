---
Atom Family: SPEC
Atom ID: AN-S-5559
Concern:
  Subject: Repository Location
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
  - AN-S-5559@6
  - AN-S-5559@5
  - AN-S-5559@4
  - AN-S-5559@1
  - AN-S-5559@2
  - AN-S-5559@3
State:
  Status: active
  Version: 7
---

## Summary

Git Remote-tracking Ref.Repository Location Declaration

## Meaning

Repository Location identifies the relevant local repository or remote address.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_remote_tracking_ref_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def repository_location : PropertyDeclaration where
  property := ⟨"Repository Location"⟩
  authority := "SSOT"
  subject := .owned (.node git_remote_tracking_ref.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

end Anechoic.Model
```
