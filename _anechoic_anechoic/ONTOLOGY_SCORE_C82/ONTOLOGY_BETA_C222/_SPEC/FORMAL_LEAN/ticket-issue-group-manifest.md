# Ticket Issue Group Manifest

## Meaning

An Issue records a question, defect, problem, opportunity, or risk.
A Ticket selects one of the concrete Issue Templates.

## Formal Manifest

```lean
def ticket_issue_parent : ModelRelationFact :=
  ⟨ticket_atom_parent.source ++ "//Issue", is_narrower_than, ticket_atom_parent.source⟩
```

## Formal Validation

```lean
#guard ticket_issue_parent.target == ticket_atom_family.1.name
```
