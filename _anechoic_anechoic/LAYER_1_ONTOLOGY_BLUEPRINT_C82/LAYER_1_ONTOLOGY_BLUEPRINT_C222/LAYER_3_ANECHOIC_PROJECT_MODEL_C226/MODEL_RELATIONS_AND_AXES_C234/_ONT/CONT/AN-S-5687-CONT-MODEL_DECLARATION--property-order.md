---
Atom Family: SPEC
Atom ID: AN-S-5687
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5687@4
  - AN-S-5687@1
  - AN-S-5687@2
  - AN-S-5687@3
State:
  Status: active
  Version: 5
---

## Summary

Property Order

## Meaning

Properties with the same owner form one chain. The first has no predecessor.
Each other Property names the sibling immediately before it.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def order_sibling_properties (siblings : List PropertyDeclaration) : Except String (List PropertyDeclaration) := do
  if siblings.isEmpty then return []
  let [first] := siblings.filter (·.after.isNone)
    | throw "a sibling group must have exactly one first Property"
  let mut current := first
  let mut ordered := [first]
  for _ in [:siblings.length - 1] do
    let [next] := siblings.filter (fun property => property.after == some current.ref)
      | throw s!"expected exactly one right-after successor for {current.ref.path}"
    ordered := next :: ordered
    current := next
  return ordered.reverse

def order_property_catalog (properties : List PropertyDeclaration) : Except String (List PropertyDeclaration) := do
  let subjects := (properties.map (·.subject)).eraseDups
  let groups ← subjects.mapM fun subject =>
    order_sibling_properties (properties.filter (·.subject == subject))
  return groups.flatten

end Anechoic.Model
```
