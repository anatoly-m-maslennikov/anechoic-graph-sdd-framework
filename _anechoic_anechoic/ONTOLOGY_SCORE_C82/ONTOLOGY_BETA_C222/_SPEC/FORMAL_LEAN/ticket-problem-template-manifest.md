# Problem Template Manifest

## Meaning

A Problem records an undesirable condition.
It may need investigation to find its cause.

## Formal Manifest

```lean
def problem_template : AtomTemplate where
  name := "Problem"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "problem"
  aliases := ["PROBLEM"]

def problem_template_parent : ModelRelationFact :=
  ⟨problem_template.ref.name, is_narrower_than, problem_template.parent.name⟩
```

## Formal Validation

```lean
#guard problem_template.accepts "problem"
```
