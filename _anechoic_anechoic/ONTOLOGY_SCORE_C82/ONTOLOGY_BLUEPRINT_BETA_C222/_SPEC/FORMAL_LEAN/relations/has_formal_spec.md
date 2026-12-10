## Summary

has_formal_spec

## Meaning

Relate a Component to a formal section in its Active Spec.
Each target identifies an Atom ID, a Version, and a section.

## Formal Manifest

```lean
def has_formal_spec : Relation where
  name := "has_formal_spec"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Component"] }
      target := {
        level := .instances
        allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"]
        reference_form := some "atom_id_version_section"
      } }
  ]
  definition := .from_evidence "Component Formal Spec References"

def has_formal_spec_parent : ModelRelationFact :=
  relation_instance_parent has_formal_spec
```
