---
Atom Family: SPEC
Atom ID: AN-S-5731
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5731@1
  - AN-S-5731@2
  - AN-S-5731@3
State:
  Status: archived
  Version: 4
---

## Summary

Bug Template Manifest

## Meaning

A Bug records a defect against expected behavior.
It identifies what needs correction.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5734
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def bug_template : AtomTemplate where
  name := "Bug"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "bug"

def bug_template_parent : ModelRelationFact :=
  ⟨bug_template.ref.name, is_narrower_than, bug_template.parent.name⟩
```
