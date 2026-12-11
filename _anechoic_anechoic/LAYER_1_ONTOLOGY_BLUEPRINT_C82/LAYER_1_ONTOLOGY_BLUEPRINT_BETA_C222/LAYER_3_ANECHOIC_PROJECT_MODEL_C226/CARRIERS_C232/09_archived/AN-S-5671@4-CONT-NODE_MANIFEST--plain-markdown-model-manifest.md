---
Atom Family: SPEC
Atom ID: AN-S-5671
Concern:
  Subject: Plain Markdown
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
  - AN-S-5671@1
  - AN-S-5671@2
  - AN-S-5671@3
State:
  Status: archived
  Version: 4
---

## Summary

Plain Markdown Model Manifest

## Meaning

Plain Markdown carries a Markdown body without YAML front matter.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5655
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def plain_markdown : Node where
  ref := ⟨markdown.ref.name ++ "//Plain Markdown"⟩
  properties := []
  authority := "SSOT"

def plain_markdown_parent : ModelRelationFact :=
  ⟨plain_markdown.ref.name, is_narrower_than, markdown.ref.name⟩
```
