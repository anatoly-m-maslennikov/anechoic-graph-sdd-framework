# Epic Template Manifest

## Meaning

An Epic groups related work.
It shares the Ticket rules inherited by Task.

## Formal Manifest

```lean
def epic_template : AtomTemplate where
  name := "Epic"
  scope := .ticket
  parent := task_template.ref
  token := "epic"

def epic_template_parent : ModelRelationFact :=
  ⟨epic_template.ref.name, is_narrower_than, epic_template.parent.name⟩
```

## Formal Validation

```lean
#guard epic_template.accepts "epic"
```
