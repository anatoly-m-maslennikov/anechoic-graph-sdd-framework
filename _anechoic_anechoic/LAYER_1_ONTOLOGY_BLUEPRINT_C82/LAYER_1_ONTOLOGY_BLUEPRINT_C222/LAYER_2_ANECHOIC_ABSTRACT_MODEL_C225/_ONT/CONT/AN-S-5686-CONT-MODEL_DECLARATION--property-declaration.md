---
Atom Family: SPEC
Atom ID: AN-S-5686
Concern:
  Subject: Property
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
  - AN-S-5686@3
  - AN-S-5686@1
  - AN-S-5686@2
State:
  Status: active
  Version: 4
---

## Summary

Property Declaration

## Meaning

Define the base Property and its root Property list.

## Formal Declaration

```lean
import LAYER_1_LEAN_EDSL_C224.model_declaration_anechoic_lean_edsl_declaration
namespace Anechoic.AbstractModel

open Anechoic.Model Anechoic.RelationModel

structure Property (Owner : Type) where
  name : String
  owner : Owner
  value_format : Type
  value_cardinality : Cardinality

def Property.root_properties : RootProperties :=
  .closed_list ["Name", "Owner", "Value Format", "Value Cardinality"]

end Anechoic.AbstractModel
```
