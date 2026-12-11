---
Atom Family: SPEC
Atom ID: AN-S-5664
Concern:
  Subject: Node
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
  - AN-S-5664@1
  - AN-S-5664@2
State:
  Status: archived
  Version: 3
---

## Summary

Node Manifest

## Meaning

Define the base Node and its root Property list.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
namespace Anechoic.AbstractModel

open Anechoic.Model Anechoic.RelationModel

structure Node where
  name : String
  deriving DecidableEq

def Node.root_properties : RootProperties := .open_list ["Name"]

end Anechoic.AbstractModel
```
