# STARTS_PROCESS_OF

## Meaning

Relate a launching Package to the Package that owns the entry point.
Derive the edge from a resolved launch site.

## Formal Manifest

```lean
def starts_process_of : Relation where
  name := "STARTS_PROCESS_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4870"
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check starts_process_of).isNone
```
