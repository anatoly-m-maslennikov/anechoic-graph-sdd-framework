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
