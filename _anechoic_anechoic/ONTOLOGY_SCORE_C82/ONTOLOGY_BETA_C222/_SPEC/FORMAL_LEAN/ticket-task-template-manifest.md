# Task Template Manifest

## Meaning

A Task records planned work.
Epic narrows Task to a larger unit of work.

## Formal Manifest

```lean
def task_template : AtomTemplate where
  name := "Task"
  scope := .ticket
  parent := ticket_atom_family.1
  token := "task"

def task_template_parent : ModelRelationFact :=
  ⟨task_template.ref.name, is_narrower_than, task_template.parent.name⟩
```

## Formal Validation

```lean
#guard task_template.accepts "task"
```
