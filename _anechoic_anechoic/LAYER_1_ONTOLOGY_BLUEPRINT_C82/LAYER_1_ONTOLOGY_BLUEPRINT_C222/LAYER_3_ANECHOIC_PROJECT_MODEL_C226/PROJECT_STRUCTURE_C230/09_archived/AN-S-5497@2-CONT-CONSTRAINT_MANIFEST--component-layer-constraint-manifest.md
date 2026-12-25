---
Atom Family: SPEC
Atom ID: AN-S-5497
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5497@1
State:
  Status: archived
  Version: 2
---

## Summary

Component Layer Constraint Manifest

## Formal Manifest

```lean
def component_layer_admitted (ordering : String) (layer : Option Int) : Bool :=
  (ordering == "Ordered" && layer.isSome) || (ordering == "Unordered" && layer.isNone)

def component_layer_constraint : InstanceConstraint (String × Option Int) where
  name := "Component Layer by Ordering"
  properties := [Component.Parameters.ordering, Component.Parameters.layer]
  holds := fun (ordering, layer) => component_layer_admitted ordering layer = true
```
