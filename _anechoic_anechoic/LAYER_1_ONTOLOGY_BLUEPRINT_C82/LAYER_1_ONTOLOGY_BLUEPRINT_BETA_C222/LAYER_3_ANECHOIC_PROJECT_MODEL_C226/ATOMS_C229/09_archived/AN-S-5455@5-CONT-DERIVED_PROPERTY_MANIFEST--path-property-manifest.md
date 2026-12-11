---
Atom Family: SPEC
Atom ID: AN-S-5455
Concern:
  Subject: Path
  Path: Atom.Header.Derived.Carrier.File
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5455@4
  - AN-S-5455@1
  - AN-S-5455@2
  - AN-S-5455@3
State:
  Status: archived
  Version: 5
---

## Summary

Path Property Manifest

## Meaning

Path describes the expected file location from the Atom and its declared placement.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5453
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Derived.Carrier.File

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.property Atom.Header.Derived.Carrier.file.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Header.Derived.Carrier.File
```
