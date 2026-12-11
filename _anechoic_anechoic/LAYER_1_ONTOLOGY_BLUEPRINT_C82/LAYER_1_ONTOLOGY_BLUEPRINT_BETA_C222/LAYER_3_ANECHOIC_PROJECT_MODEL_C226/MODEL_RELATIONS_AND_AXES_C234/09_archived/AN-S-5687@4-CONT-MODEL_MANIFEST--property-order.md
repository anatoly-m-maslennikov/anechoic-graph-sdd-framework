---
Atom Family: SPEC
Atom ID: AN-S-5687
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5687@1
  - AN-S-5687@2
  - AN-S-5687@3
State:
  Status: archived
  Version: 4
---

## Summary

Property Order

## Meaning

Properties with the same owner form one chain. The first has no predecessor.
Each other Property names the sibling immediately before it.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5824
def order_sibling_properties (siblings : List PropertyManifest) : Except String (List PropertyManifest) := do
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

def order_property_catalog (properties : List PropertyManifest) : Except String (List PropertyManifest) := do
  let subjects := (properties.map (·.subject)).eraseDups
  let groups ← subjects.mapM fun subject =>
    order_sibling_properties (properties.filter (·.subject == subject))
  return groups.flatten
```
