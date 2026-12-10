## Summary

IS_INSTANTIATION_OF

## Meaning

Classify a Project Model declaration by its abstract Model kind.
The target is an abstract kind in the Metamodel.

## Formal Manifest

```lean
def is_instantiation_of : Relation where
  name := "IS_INSTANTIATION_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Graph/Node"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Node"] } },
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .metamodel_entities, allowed_types := ["Property"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Relation"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Relation"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Axis", "Graph/Axis//Meta Axis"] } }
  ]
  definition := .ssot

def relation_model_parent (relation : Relation) : ModelRelationFact :=
  ⟨relation_model_id relation, is_instantiation_of, relation_classifier⟩

def is_instantiation_of_parent : ModelRelationFact :=
  relation_model_parent is_instantiation_of
```
