# WRITES_STATE_OWNED_BY

## Meaning

Relate a writing Package to the Package that owns the resource.
Derive the edge from a resolved write of that resource.

## Formal Manifest

```lean
def writes_state_owned_by : Relation where
  name := "WRITES_STATE_OWNED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4874"
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check writes_state_owned_by).isNone
```
