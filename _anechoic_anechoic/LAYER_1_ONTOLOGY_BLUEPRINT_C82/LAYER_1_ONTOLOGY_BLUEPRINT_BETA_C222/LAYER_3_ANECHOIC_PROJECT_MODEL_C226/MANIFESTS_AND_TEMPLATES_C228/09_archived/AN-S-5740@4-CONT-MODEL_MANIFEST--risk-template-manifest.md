---
Atom Family: SPEC
Atom ID: AN-S-5740
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5740@1
  - AN-S-5740@2
  - AN-S-5740@3
State:
  Status: archived
  Version: 4
---

## Summary

Risk Template Manifest

## Meaning

A Risk records an uncertain event or condition that could cause harm.
It can be assessed before it occurs.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5734
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def risk_template : AtomTemplate where
  name := "Risk"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "risk"

def risk_template_parent : ModelRelationFact :=
  ⟨risk_template.ref.name, is_narrower_than, risk_template.parent.name⟩
```
