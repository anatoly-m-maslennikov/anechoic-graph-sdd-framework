---
Atom Family: SPEC
Atom ID: AN-S-5481
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5481@4
  - AN-S-5481@1
  - AN-S-5481@2
  - AN-S-5481@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom Status Instance

## Meaning

A Status instance holds a value in the declared Status format.
It uses the format from the Status Property.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5471
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Revision

structure Status where
  value : status.value.format

end Atom.Header.Revision
```
