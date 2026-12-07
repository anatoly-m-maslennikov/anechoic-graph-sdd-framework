# SERVES

## Meaning

Relate an Applicable Principle or Project Contract to its governing purpose.
The target is an admitted Project Manifest or Project Goal.

## Formal Manifest

```lean
def serves : Relation where
  name := "SERVES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract//Project Contract"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Project Manifest", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Purpose//Project Goal"] } }
  ]
  definition := .ssot
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check serves).isNone
```
