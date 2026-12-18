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
  - AN-S-5497@5
  - AN-S-5497@4
  - AN-S-5497@1
  - AN-S-5497@2
  - AN-S-5497@3
State:
  Status: active
  Version: 6
---

## Summary

Component Order Constraint Manifest

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_order_number_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_ordered_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component_order_admitted (ordered : Bool) (number : Option Int) : Bool :=
  ordered == number.isSome

def component_order_constraint : InstanceConstraint (Bool × Option Int) where
  name := "Component Order Number by Ordered Flag"
  properties := [Component.Parameters.Order.ordered, Component.Parameters.Order.order_number]
  holds := fun (ordered, number) => component_order_admitted ordered number = true

end Anechoic.Model
```
