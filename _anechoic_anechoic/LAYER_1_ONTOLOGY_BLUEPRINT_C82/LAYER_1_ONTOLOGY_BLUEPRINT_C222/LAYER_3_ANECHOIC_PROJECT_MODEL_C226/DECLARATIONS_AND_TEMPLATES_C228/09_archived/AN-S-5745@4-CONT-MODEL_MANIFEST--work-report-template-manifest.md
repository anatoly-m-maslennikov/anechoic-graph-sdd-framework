---
Atom Family: SPEC
Atom ID: AN-S-5745
Concern:
  Subject: Work Report
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Asset
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5745@1
  - AN-S-5745@2
  - AN-S-5745@3
State:
  Status: archived
  Version: 4
---

## Summary

Work Report Template Manifest

## Meaning

A Work Report records the changes, checks, results, and remaining gaps of work.
It belongs to the Ticket Asset group.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5729
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def work_report_template : AtomTemplate where
  name := "Work Report"
  scope := .ticket
  parent := ⟨ticket_asset_parent.source⟩
  token := "work_report"

def work_report_template_parent : ModelRelationFact :=
  ⟨work_report_template.ref.name, is_narrower_than, work_report_template.parent.name⟩
```
