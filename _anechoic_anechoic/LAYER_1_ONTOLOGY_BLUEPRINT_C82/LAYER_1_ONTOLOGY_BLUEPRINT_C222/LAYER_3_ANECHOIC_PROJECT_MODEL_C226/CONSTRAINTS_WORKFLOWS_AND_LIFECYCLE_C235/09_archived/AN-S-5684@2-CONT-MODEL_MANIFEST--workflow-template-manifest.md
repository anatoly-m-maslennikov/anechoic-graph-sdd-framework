---
Atom Family: SPEC
Atom ID: AN-S-5684
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5684@1
State:
  Status: archived
  Version: 2
---

## Summary

Workflow Template Manifest

## Meaning

A Workflow names Project configuration for an ordered workflow.
The Anechoic Model supplies this Template to Project Config.

## Formal Manifest

```lean
def workflow_template : AtomTemplate where
  name := "Workflow"
  scope := .project_config
  parent := project_config_atom_family.1
  token := "workflow"

def workflow_template_parent : ModelRelationFact :=
  ⟨workflow_template.ref.name, is_narrower_than, workflow_template.parent.name⟩
```
