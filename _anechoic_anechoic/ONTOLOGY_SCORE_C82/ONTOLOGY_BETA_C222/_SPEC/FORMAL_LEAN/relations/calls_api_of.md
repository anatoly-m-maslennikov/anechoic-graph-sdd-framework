# CALLS_API_OF

## Meaning

Relate a calling Package to the Package that owns the called operation.
Derive the edge from a resolved call.

## Formal Manifest

```lean
def calls_api_of : Relation where
  name := "CALLS_API_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4868"
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check calls_api_of).isNone
```
