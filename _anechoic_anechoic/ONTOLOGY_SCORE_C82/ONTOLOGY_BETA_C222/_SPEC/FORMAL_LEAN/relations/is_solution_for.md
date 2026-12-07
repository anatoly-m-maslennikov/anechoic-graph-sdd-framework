# IS_SOLUTION_FOR

## Meaning

Relate an Atom to the Contract whose guarantee it implements.
The target identifies the guarantee the source addresses.

## Formal Manifest

```lean
def is_solution_for : Relation where
  name := "IS_SOLUTION_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract"] } }
  ]
  definition := .ssot
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_solution_for).isNone
```
