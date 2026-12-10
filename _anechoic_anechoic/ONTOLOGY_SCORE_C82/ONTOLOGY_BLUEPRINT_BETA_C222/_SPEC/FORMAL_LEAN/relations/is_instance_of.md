## Summary

IS_INSTANCE_OF

## Meaning

Relate an instance to the Model entity that classifies it.
This applies to instances classified by the Model.

## Formal Manifest

```lean
def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]

def is_instance_of_parent : ModelRelationFact :=
  relation_model_parent is_instance_of
```
