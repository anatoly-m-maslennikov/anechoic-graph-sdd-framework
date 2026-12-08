## Summary

CONTAINS_RECURSIVELY

## Meaning

Relate a container to any member reached through one or more CONTAINS edges.
Materialize recursive containment in the DB.

## Formal Manifest

```lean
def contains_recursively : Relation where
  name := "CONTAINS_RECURSIVELY"
  endpoints := [
    { source := { level := .model_entities_or_instances }
      target := { level := .model_entities_or_instances } }
  ]
  definition := .transitive_closure_of "CONTAINS"

def contains_recursively_parent : ModelRelationFact :=
  relation_instance_parent contains_recursively
```
