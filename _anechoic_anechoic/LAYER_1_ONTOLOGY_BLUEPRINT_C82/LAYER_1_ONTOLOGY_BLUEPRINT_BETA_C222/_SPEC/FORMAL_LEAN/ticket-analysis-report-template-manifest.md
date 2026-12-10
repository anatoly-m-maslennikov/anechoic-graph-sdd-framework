## Summary

Analysis Report Template Manifest

## Meaning

An Analysis Report records a topic, approach, and results.
It belongs to the Ticket Asset group.

## Formal Manifest

```lean
def analysis_report_template : AtomTemplate where
  name := "Analysis Report"
  scope := .ticket
  parent := ⟨ticket_asset_parent.source⟩
  token := "analysis_report"

def analysis_report_template_parent : ModelRelationFact :=
  ⟨analysis_report_template.ref.name, is_narrower_than, analysis_report_template.parent.name⟩
```
