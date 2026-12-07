# IS_REPLACEMENT_FOR

## Meaning

Relate a successor Atom to one of the predecessors it supersedes.
A replacement Draft identifies the exact predecessor revision.

## Formal Manifest

```lean
def is_replacement_for : Relation where
  name := "IS_REPLACEMENT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] } }
  ]
  definition := .ssot
  forbidden_status_pairs := [("active", "active")]
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_replacement_for).isNone
```
