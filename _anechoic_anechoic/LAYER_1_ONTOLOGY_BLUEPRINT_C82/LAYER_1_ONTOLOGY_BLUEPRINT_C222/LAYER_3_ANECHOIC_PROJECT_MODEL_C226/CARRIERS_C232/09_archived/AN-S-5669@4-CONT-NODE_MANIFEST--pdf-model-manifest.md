---
Atom Family: SPEC
Atom ID: AN-S-5669
Concern:
  Subject: PDF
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
  - AN-S-5669@1
  - AN-S-5669@2
  - AN-S-5669@3
State:
  Status: archived
  Version: 4
---

## Summary

PDF Model Manifest

## Meaning

A PDF File carries a Portable Document Format document.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5434
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def pdf_file : Node where
  ref := ⟨asset_file.ref.name ++ "//PDF"⟩
  properties := []
  authority := "SSOT"

def pdf_file_parent : ModelRelationFact :=
  ⟨pdf_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
