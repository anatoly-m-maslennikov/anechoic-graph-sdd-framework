---
Atom Family: SPEC
Atom ID: AN-S-5736
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5736@1
State:
  Status: archived
  Version: 2
---

## Summary

Opportunity Template Manifest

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
