---
Atom Family: SPEC
Atom ID: AN-S-5664
Concern:
  Subject: Node
  Path: Graph
  Relation: IS_CONTAINED_BY
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5664@3
  - AN-S-5664@1
  - AN-S-5664@2
State:
  Status: active
  Version: 4
---

## Summary

Node Declaration

## Meaning

Define the base Node and its root Property list.

## Formal Declaration

```lean
import LAYER_1_LEAN_EDSL_C224.model_declaration_anechoic_lean_edsl_declaration
namespace Anechoic.AbstractModel

open Anechoic.Model Anechoic.RelationModel

structure Node where
  name : String
  deriving DecidableEq

def Node.root_properties : RootProperties := .open_list ["Name"]

end Anechoic.AbstractModel
```
