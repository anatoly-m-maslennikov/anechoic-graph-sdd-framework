# IMPORTS

## Meaning

Relate the importing Package to the Package it imports.
Derive the edge from a resolved import occurrence.

## Formal Manifest

```lean
def imports : Relation where
  name := "IMPORTS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4861"
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check imports).isNone
```
