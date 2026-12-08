## Summary

IS_INSTANCE_OF

## Meaning

Relate an instance to the Model entity that classifies it.
An Axis declaration is a Model instance of Axis or Meta Axis.

## Formal Manifest

```lean
def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis", "Graph/Axis$Meta Axis"] } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]
```
