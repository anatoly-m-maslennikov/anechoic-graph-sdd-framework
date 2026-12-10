---
Atom Family: SPEC
Atom ID: AN-S-5732
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5732@1
State:
  Status: archived
  Version: 2
---

## Summary

Epic Template Manifest

## Meaning

An Epic groups related work.
It shares the Ticket rules inherited by Task.

## Formal Manifest

```lean
def epic_template : AtomTemplate where
  name := "Epic"
  scope := .ticket
  parent := task_template.ref
  token := "epic"

def epic_template_parent : ModelRelationFact :=
  ⟨epic_template.ref.name, is_narrower_than, epic_template.parent.name⟩
```
