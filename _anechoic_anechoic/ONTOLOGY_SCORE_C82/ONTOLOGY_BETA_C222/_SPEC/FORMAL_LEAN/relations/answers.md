# ANSWERS

## Meaning

Relate a Component Solution to its Component Manifest.
The Solution explains how the Component meets the Manifest's Contract.

## Formal Manifest

```lean
def answers : Relation where
  name := "ANSWERS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Solution"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Component Manifest"] } }
  ]
  definition := .ssot
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check answers).isNone
```
