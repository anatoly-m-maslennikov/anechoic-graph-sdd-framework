## Summary

Project Manifest Template

## Meaning

A Project Manifest is a Component Manifest for the Project root.

## Formal Manifest

```lean
def project_manifest_template : AtomTemplate where
  name := "Project Manifest"
  scope := .project
  parent := component_manifest_template.ref
  token := "project_manifest"

def project_manifest_template_parent : ModelRelationFact :=
  ⟨project_manifest_template.ref.name, is_narrower_than, project_manifest_template.parent.name⟩
```
