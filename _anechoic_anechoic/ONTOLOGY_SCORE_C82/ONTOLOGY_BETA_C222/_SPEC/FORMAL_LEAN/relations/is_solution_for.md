## Summary

IS_SOLUTION_FOR

## Meaning

Relate an Atom to the Contract whose guarantee it implements.
The target identifies the guarantee the source addresses.

## Formal Manifest

```lean
def is_solution_for : Relation where
  name := "IS_SOLUTION_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract"] } }
  ]
  definition := .ssot

def is_solution_for_parent : ModelRelationFact :=
  relation_instance_parent is_solution_for
```
