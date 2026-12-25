---
Atom Family: SPEC
Atom ID: AN-S-5656
Concern:
  Subject: Markdown with YAML Front Matter
  Path: Carrier/Filesystem/File//Asset File//Markdown
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5656@1
State:
  Status: archived
  Version: 2
---

## Summary

Markdown with YAML Front Matter Model Manifest

## Meaning

Markdown with YAML Front Matter carries YAML metadata before the Markdown body.

## Formal Manifest

```lean
def markdown_yaml_front_matter : Node where
  ref := ⟨markdown.ref.name ++ "//Markdown with YAML Front Matter"⟩
  properties := []
  authority := "SSOT"

def markdown_yaml_front_matter_parent : ModelRelationFact :=
  ⟨markdown_yaml_front_matter.ref.name, is_narrower_than, markdown.ref.name⟩
```
