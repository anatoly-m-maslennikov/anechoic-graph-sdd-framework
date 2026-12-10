## Summary

calls_api_of

## Meaning

Relate a calling Package to the Package that owns the called operation.
Derive the edge from a resolved call.

## Formal Manifest

```lean
def calls_api_of : Relation where
  name := "calls_api_of"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4868"

def calls_api_of_parent : ModelRelationFact :=
  relation_instance_parent calls_api_of
```
