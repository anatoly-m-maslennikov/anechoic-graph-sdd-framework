---
Atom Family: SPEC
Atom ID: AN-S-5694
Concern:
  Subject: Relation
  Path: Graph
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5694@3
  - AN-S-5694@1
  - AN-S-5694@2
State:
  Status: active
  Version: 4
---

## Summary

Relation Manifest

## Meaning

Define the base Relation and its root Property list.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
namespace Anechoic.AbstractModel

open Anechoic.Model Anechoic.RelationModel

structure Relation (Endpoint : Type) where
  name : String
  source : Endpoint
  target : Endpoint

def Relation.root_properties : RootProperties := .closed_list ["Name", "Source", "Target"]

end Anechoic.AbstractModel
```
