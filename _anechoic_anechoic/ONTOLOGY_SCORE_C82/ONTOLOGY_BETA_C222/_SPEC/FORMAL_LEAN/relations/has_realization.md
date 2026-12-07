# HAS_REALIZATION

## Meaning

Relate an Atom to a Package or Module that realizes it.
Use the binding declared in the Package's Spec Bind sidecar.

## Formal Manifest

```lean
def has_realization : Relation where
  name := "HAS_REALIZATION"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module"] } }
  ]
  definition := .ssot
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_realization).isNone
```
