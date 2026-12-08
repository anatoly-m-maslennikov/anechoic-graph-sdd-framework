# Workflow Template Manifest

## Meaning

A Workflow names Project configuration for an ordered workflow.
The Anechoic Project Model supplies this Template to Project Config.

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

## Formal Validation

```lean
#guard workflow_template.accepts "workflow"
```
