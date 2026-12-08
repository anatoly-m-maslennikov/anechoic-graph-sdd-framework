# Work Report Template Manifest

## Meaning

A Work Report records the changes, checks, results, and remaining gaps of work.
It belongs to the Ticket family.

## Formal Manifest

```lean
def work_report_template : AtomTemplate where
  name := "Work Report"
  scope := .ticket
  parent := ticket_atom_family.1
  token := "work_report"

def work_report_template_parent : ModelRelationFact :=
  ⟨work_report_template.ref.name, is_narrower_than, work_report_template.parent.name⟩
```

## Formal Validation

```lean
#guard work_report_template.accepts "work_report"
```
