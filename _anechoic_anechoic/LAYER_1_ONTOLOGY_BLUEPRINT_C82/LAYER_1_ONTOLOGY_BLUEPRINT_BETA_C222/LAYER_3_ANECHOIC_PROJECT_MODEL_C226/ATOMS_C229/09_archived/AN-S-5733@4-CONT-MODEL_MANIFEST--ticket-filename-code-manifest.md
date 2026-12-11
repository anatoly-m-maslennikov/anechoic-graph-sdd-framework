---
Atom Family: SPEC
Atom ID: AN-S-5733
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5733@1
  - AN-S-5733@2
  - AN-S-5733@3
State:
  Status: archived
  Version: 4
---

## Summary

Ticket Filename Code Manifest

## Meaning

Ticket filenames use `T` for Tasks, `A` for Assets, and `I` for Issues.
The Model branch determines the filename code. Navigation labels, Atom IDs, and exact references retain their own meaning.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5729
import Anechoic.Atoms.AN_S_5734
import Anechoic.Atoms.AN_S_5744
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def ticket_filename_code_at (address : String) : Option String :=
  [(task_template.ref.name, "T"), (ticket_asset_parent.source, "A"), (ticket_issue_parent.source, "I")].findSome?
    fun (branch, code) =>
      if address == branch || address.startsWith (branch ++ "//") then some code else none

def ticket_filename_code (template : AtomTemplate) : Option String :=
  if template.scope == .ticket then ticket_filename_code_at template.ref.name else none
```
