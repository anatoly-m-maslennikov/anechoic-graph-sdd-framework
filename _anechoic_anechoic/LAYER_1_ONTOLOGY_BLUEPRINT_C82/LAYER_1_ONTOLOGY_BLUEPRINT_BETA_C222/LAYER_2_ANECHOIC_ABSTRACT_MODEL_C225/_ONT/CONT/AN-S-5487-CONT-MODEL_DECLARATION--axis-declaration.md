---
Atom Family: SPEC
Atom ID: AN-S-5487
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5487@3
  - AN-S-5487@1
  - AN-S-5487@2
State:
  Status: active
  Version: 4
---

## Summary

Axis Declaration

## Meaning

Define the base Axis and its root Property list.

## Formal Declaration

```lean
import LAYER_1_LEAN_EDSL_C224.model_declaration_anechoic_lean_edsl_declaration
namespace Anechoic.AbstractModel

open Anechoic.Model Anechoic.RelationModel

structure Axis where
  name : String
  allowed_values : Option (ValueRule String)

def Axis.root_properties : RootProperties := .open_list ["Name", "Allowed Values"]

end Anechoic.AbstractModel
```
