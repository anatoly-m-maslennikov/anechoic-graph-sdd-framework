---
Atom Family: SPEC
Atom ID: AN-S-5487
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5487@1
  - AN-S-5487@2
State:
  Status: archived
  Version: 3
---

## Summary

Axis Manifest

## Meaning

Define the base Axis and its root Property list.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
namespace Anechoic.AbstractModel

open Anechoic.Model Anechoic.RelationModel

structure Axis where
  name : String
  allowed_values : Option (ValueRule String)

def Axis.root_properties : RootProperties := .open_list ["Name", "Allowed Values"]

end Anechoic.AbstractModel
```
