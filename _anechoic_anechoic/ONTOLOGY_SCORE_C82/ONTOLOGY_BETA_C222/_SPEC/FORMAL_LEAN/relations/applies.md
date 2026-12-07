# APPLIES

## Meaning

Relate an Applicable Principle to the Axiom it applies.
Both endpoints are declared Specification types.

## Formal Manifest

```lean
def applies : Relation where
  name := "APPLIES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom"] } }
  ]
  definition := .ssot
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check applies).isNone
```
