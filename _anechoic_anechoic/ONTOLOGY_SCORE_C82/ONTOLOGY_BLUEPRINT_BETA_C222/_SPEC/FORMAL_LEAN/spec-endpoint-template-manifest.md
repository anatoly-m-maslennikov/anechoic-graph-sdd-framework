## Summary

Endpoint Manifest Template

## Meaning

An Endpoint Manifest declares the interface and implementation of one API Endpoint.
Its Spec Atom belongs to the owning Component.

## Formal Manifest

```lean
def endpoint_manifest_template : AtomTemplate where
  name := "Endpoint Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "endpoint_manifest"

def endpoint_manifest_template_parent : ModelRelationFact :=
  ⟨endpoint_manifest_template.ref.name, is_narrower_than, endpoint_manifest_template.parent.name⟩
```
