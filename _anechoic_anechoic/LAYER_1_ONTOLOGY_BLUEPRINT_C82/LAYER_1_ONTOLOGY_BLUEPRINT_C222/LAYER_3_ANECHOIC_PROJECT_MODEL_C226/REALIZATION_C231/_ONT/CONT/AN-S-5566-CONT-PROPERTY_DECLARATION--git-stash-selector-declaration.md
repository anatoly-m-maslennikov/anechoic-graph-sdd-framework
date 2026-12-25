---
Atom Family: SPEC
Atom ID: AN-S-5566
Concern:
  Subject: Selector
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
  - AN-S-5566@6
  - AN-S-5566@5
  - AN-S-5566@4
  - AN-S-5566@1
  - AN-S-5566@2
  - AN-S-5566@3
State:
  Status: active
  Version: 7
---

## Summary

Git Stash.Selector Declaration

## Meaning

Selector is the stash reference at the observed repository state.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_stash_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def selector : PropertyDeclaration where
  property := ⟨"Selector"⟩
  authority := "SSOT"
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Stash»

end Anechoic.Model
```
