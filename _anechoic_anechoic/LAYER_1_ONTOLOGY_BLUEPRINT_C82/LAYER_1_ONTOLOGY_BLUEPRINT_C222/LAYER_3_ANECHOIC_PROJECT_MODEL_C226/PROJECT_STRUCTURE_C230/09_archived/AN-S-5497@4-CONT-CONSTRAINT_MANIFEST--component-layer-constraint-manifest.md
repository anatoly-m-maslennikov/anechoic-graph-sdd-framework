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
  - AN-S-5497@2
  - AN-S-5497@3
State:
  Status: archived
  Version: 4
---

## Summary

Component Layer Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5498
import Anechoic.Atoms.AN_S_5502
import Anechoic.Atoms.AN_S_5649
import Anechoic.Atoms.AN_S_5824
def component_layer_admitted (ordering : String) (layer : Option Int) : Bool :=
  (ordering == "Ordered" && layer.isSome) || (ordering == "Unordered" && layer.isNone)

def component_layer_constraint : InstanceConstraint (String × Option Int) where
  name := "Component Layer by Ordering"
  properties := [Component.Parameters.ordering, Component.Parameters.layer]
  holds := fun (ordering, layer) => component_layer_admitted ordering layer = true
```
