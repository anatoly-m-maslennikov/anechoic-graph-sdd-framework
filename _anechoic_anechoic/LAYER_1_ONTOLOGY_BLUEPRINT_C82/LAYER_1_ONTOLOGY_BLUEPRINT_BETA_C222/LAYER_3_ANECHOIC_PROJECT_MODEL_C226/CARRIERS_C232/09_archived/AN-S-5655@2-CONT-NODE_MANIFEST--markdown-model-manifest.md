---
Atom Family: SPEC
Atom ID: AN-S-5655
Concern:
  Subject: Markdown
  Path: Carrier/Filesystem/File//Asset File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5655@1
State:
  Status: archived
  Version: 2
---

## Summary

Markdown Model Manifest

## Meaning

A Markdown File carries Markdown content.

## Formal Manifest

```lean
def markdown : Node where
  ref := ⟨asset_file.ref.name ++ "//Markdown"⟩
  properties := []
  authority := "SSOT"

def markdown_parent : ModelRelationFact :=
  ⟨markdown.ref.name, is_narrower_than, asset_file.ref.name⟩
```
