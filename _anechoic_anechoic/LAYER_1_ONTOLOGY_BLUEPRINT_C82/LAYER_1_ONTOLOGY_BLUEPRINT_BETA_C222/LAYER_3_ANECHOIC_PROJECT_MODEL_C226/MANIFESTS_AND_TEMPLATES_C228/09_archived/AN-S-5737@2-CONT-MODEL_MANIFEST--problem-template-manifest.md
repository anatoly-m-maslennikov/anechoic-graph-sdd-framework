---
Atom Family: SPEC
Atom ID: AN-S-5737
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5737@1
State:
  Status: archived
  Version: 2
---

## Summary

Problem Template Manifest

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
