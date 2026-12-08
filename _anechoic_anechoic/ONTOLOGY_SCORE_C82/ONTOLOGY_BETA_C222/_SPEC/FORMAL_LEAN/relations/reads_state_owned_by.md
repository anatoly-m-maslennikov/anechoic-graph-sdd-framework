## Summary

READS_STATE_OWNED_BY

## Meaning

Relate a reading Package to the Package that owns the resource.
Derive the edge from a resolved read of that resource.

## Formal Manifest

```lean
def reads_state_owned_by : Relation where
  name := "READS_STATE_OWNED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4872"

def reads_state_owned_by_parent : ModelRelationFact :=
  relation_instance_parent reads_state_owned_by
```
