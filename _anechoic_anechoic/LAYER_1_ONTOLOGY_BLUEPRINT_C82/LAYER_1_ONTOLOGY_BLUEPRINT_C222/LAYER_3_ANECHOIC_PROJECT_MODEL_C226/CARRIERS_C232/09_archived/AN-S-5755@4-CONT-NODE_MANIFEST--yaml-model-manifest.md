---
Atom Family: SPEC
Atom ID: AN-S-5755
Concern:
  Subject: YAML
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
  - AN-S-5755@1
  - AN-S-5755@2
  - AN-S-5755@3
State:
  Status: archived
  Version: 4
---

## Summary

YAML Model Manifest

## Meaning

A YAML File carries YAML content.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5434
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def yaml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//YAML"⟩
  properties := []
  authority := "SSOT"

def yaml_file_parent : ModelRelationFact :=
  ⟨yaml_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
