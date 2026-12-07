# CONTRIBUTES_TO

## Meaning

Relate a Specification to the claim it supports.
Verification establishes whether that claim is satisfied.

## Formal Manifest

```lean
def contributes_to : Relation where
  name := "CONTRIBUTES_TO"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] } }
  ]
  definition := .ssot
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check contributes_to).isNone
```
