---
Atom Family: SPEC
Atom ID: AN-S-5459
Concern:
  Subject: Atom Family
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5459@1
  - AN-S-5459@2
  - AN-S-5459@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Header.Atom Family Manifest

## Meaning

Atom Family selects the rules for this Atom.
Its source markers are SPEC, TKT, and PROJECT_CONFIG.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def family : PropertyManifest where
  property := ⟨"Atom Family"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := exactly 1
  value := {
    format := AtomFamily
    cardinality := exactly 1
    rule := some (.closed_list [.spec, .ticket, .project_config])
    authority := some "SSOT"
  }

end Atom.Header
```
