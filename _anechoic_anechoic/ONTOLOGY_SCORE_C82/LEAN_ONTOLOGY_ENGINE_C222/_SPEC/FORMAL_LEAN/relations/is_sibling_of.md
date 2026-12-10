## Summary

is_sibling_of

## Meaning

Relate two distinct Packages with the same immediate parent.
Derive both directions from the shared parent.

## Formal Manifest

```lean
def is_sibling_of : Relation where
  name := "is_sibling_of"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4865"

def is_sibling_of_parent : ModelRelationFact :=
  relation_instance_parent is_sibling_of
```
