---
Atom Family: SPEC
Atom ID: AN-S-5738
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5738@1
  - AN-S-5738@2
State:
  Status: archived
  Version: 3
---

## Summary

Question Template Manifest

## Meaning

A Question asks for information or a ruling.
It stays open until it has an answer or disposition.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5734
import Anechoic.Atoms.AN_S_5795
def question_template : AtomTemplate where
  name := "Question"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "question"

def question_template_parent : ModelRelationFact :=
  ⟨question_template.ref.name, is_narrower_than, question_template.parent.name⟩
```
