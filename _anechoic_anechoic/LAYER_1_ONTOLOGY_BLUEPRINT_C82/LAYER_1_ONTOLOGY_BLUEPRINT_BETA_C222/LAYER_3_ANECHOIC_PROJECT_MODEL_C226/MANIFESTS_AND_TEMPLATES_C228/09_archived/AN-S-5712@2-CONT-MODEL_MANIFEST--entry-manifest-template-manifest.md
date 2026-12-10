---
Atom Family: SPEC
Atom ID: AN-S-5712
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5712@1
State:
  Status: archived
  Version: 2
---

## Summary

Entry Manifest Template Manifest

## Meaning

An Entry Manifest describes one entry of a Component.
The Anechoic Model declares this Template.

## Formal Manifest

```lean
def entry_manifest_template : AtomTemplate where
  name := "Entry Manifest"
  scope := .project
  parent := ⟨spec_manifest_parent.source⟩
  token := "entry_manifest"
  allows_omission := true

def entry_manifest_template_parent : ModelRelationFact :=
  ⟨entry_manifest_template.ref.name, is_narrower_than, entry_manifest_template.parent.name⟩
```
