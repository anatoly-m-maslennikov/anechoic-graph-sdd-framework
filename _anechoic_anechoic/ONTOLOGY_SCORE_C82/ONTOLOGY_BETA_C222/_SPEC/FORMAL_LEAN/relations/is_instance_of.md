## Summary

IS_INSTANCE_OF

## Meaning

Relate an instance to the Model entity that classifies it.
Axis and Relation declarations are instances of their Model classifiers.

## Formal Manifest

```lean
def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis", "Graph/Axis$Meta Axis"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Relation"] }
      target := { level := .model_entities, allowed_types := ["Graph/Relation"] } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]

def relation_instance_parent (relation : Relation) : ModelRelationFact :=
  ⟨relation_instance_id relation, is_instance_of, relation_classifier⟩

def is_instance_of_parent : ModelRelationFact :=
  relation_instance_parent is_instance_of
```
