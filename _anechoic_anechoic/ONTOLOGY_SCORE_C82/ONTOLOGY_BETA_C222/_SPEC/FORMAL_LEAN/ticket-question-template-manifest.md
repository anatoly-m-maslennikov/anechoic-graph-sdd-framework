# Question Template Manifest

## Meaning

A Question asks for information or a ruling.
It stays open until it has an answer or disposition.

## Formal Manifest

```lean
def question_template : AtomTemplate where
  name := "Question"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "question"

def question_template_parent : ModelRelationFact :=
  ⟨question_template.ref.name, is_narrower_than, question_template.parent.name⟩
```

## Formal Validation

```lean
#guard question_template.accepts "question"
```
