---
Atom Family: SPEC
Atom ID: AN-S-5728
Concern:
  Subject: Analysis Report
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Asset
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5728@1
State:
  Status: archived
  Version: 2
---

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
