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
  - AN-S-5732@2
  - AN-S-5732@3
State:
  Status: archived
  Version: 4
---

## Summary

Epic Template Manifest

## Meaning

An Epic groups related work.
It shares the Ticket rules inherited by Task.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5744
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def epic_template : AtomTemplate where
  name := "Epic"
  scope := .ticket
  parent := task_template.ref
  token := "epic"

def epic_template_parent : ModelRelationFact :=
  ⟨epic_template.ref.name, is_narrower_than, epic_template.parent.name⟩
```
