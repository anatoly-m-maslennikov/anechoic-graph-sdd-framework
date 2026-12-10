---
Atom Family: SPEC
Atom ID: AN-S-5731
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

Bug Template Manifest

## Meaning

A Bug records a defect against expected behavior.
It identifies what needs correction.

## Formal Manifest

```lean
def bug_template : AtomTemplate where
  name := "Bug"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "bug"

def bug_template_parent : ModelRelationFact :=
  ⟨bug_template.ref.name, is_narrower_than, bug_template.parent.name⟩
```
