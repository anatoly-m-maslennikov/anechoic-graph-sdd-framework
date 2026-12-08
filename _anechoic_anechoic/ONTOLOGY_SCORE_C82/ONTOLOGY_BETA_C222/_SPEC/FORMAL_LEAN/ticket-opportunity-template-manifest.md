# Opportunity Template Manifest

## Meaning

An Opportunity records a possible improvement.
Its value can be evaluated before work is planned.

## Formal Manifest

```lean
def opportunity_template : AtomTemplate where
  name := "Opportunity"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "opportunity"
  aliases := ["Opportunity"]

def opportunity_template_parent : ModelRelationFact :=
  ⟨opportunity_template.ref.name, is_narrower_than, opportunity_template.parent.name⟩
```

## Formal Validation

```lean
#guard opportunity_template.accepts "opportunity"
```
