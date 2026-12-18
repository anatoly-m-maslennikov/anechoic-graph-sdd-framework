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
  - AN-S-5497@4
  - AN-S-5497@1
  - AN-S-5497@2
  - AN-S-5497@3
State:
  Status: archived
  Version: 5
---

## Summary

Component Layer Constraint Manifest

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_layer_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_ordering_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component_layer_admitted (ordering : String) (layer : Option Int) : Bool :=
  (ordering == "Ordered" && layer.isSome) || (ordering == "Unordered" && layer.isNone)

def component_layer_constraint : InstanceConstraint (String × Option Int) where
  name := "Component Layer by Ordering"
  properties := [Component.Parameters.ordering, Component.Parameters.layer]
  holds := fun (ordering, layer) => component_layer_admitted ordering layer = true

end Anechoic.Model
```
