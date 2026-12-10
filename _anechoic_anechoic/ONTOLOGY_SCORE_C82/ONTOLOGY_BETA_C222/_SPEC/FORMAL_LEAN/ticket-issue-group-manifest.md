## Summary

Ticket Issue Group Manifest

## Meaning

An Issue records a question, defect, problem, opportunity, or risk.
The Issue Template accepts an optional navigation label.

## Formal Manifest

```lean
def issue_template : AtomTemplate where
  name := "Issue"
  scope := .ticket
  parent := ticket_atom_family.1
  token := "issue"

def ticket_issue_parent : ModelRelationFact :=
  ⟨issue_template.ref.name, is_narrower_than, issue_template.parent.name⟩
```
