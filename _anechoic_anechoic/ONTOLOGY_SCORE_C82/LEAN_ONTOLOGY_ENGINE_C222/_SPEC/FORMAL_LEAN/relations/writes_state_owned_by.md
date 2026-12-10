## Summary

writes_state_owned_by

## Meaning

Relate a writing Package to the Package that owns the resource.
Derive the edge from a resolved write of that resource.

## Formal Manifest

```lean
def writes_state_owned_by : Relation where
  name := "writes_state_owned_by"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4874"

def writes_state_owned_by_parent : ModelRelationFact :=
  relation_instance_parent writes_state_owned_by
```
