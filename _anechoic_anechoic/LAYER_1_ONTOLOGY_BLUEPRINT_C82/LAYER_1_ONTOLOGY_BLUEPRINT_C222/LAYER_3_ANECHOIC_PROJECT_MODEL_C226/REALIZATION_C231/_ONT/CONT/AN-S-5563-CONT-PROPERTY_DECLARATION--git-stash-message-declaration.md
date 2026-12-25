---
Atom Family: SPEC
Atom ID: AN-S-5563
Concern:
  Subject: Message
  Path: Graph/Node//Artifact//Git Artifact//Git Stash
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5563@6
  - AN-S-5563@5
  - AN-S-5563@4
  - AN-S-5563@1
  - AN-S-5563@2
  - AN-S-5563@3
State:
  Status: active
  Version: 7
---

## Summary

Git Stash.Message Declaration

## Meaning

Message carries the stash description when available.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_stash_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def message : PropertyDeclaration where
  property := ⟨"Message"⟩
  authority := "SSOT"
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Commit ID"]⟩
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Stash»

end Anechoic.Model
```
