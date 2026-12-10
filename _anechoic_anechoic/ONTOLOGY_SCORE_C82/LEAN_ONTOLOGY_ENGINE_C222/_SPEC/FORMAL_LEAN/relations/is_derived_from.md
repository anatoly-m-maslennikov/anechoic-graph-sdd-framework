## Summary

IS_DERIVED_FROM

## Meaning

Relate a derived Artifact to the Carrier content it used.
The target identifies the exact source content version.

## Formal Manifest

```lean
def is_derived_from : Relation where
  name := "IS_DERIVED_FROM"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//Derived"] }
      target := { level := .instances, allowed_types := ["Carrier"], reference_form := some "exact_source_content_version" } }
  ]
  definition := .from_evidence "AN-S-2680"

def is_derived_from_parent : ModelRelationFact :=
  relation_instance_parent is_derived_from
```
