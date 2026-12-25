---
Atom Family: SPEC
Atom ID: AN-S-5740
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

Risk Template Manifest

## Meaning

A Risk records an uncertain event or condition that could cause harm.
It can be assessed before it occurs.

## Formal Manifest

```lean
def risk_template : AtomTemplate where
  name := "Risk"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "risk"

def risk_template_parent : ModelRelationFact :=
  ⟨risk_template.ref.name, is_narrower_than, risk_template.parent.name⟩
```
