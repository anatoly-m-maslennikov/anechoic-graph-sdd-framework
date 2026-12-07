# IS_SIBLING_OF

## Meaning

Relate two distinct Packages with the same immediate parent.
Derive both directions from the shared parent.

## Formal Manifest

```lean
def is_sibling_of : Relation where
  name := "IS_SIBLING_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4865"
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_sibling_of).isNone
```
