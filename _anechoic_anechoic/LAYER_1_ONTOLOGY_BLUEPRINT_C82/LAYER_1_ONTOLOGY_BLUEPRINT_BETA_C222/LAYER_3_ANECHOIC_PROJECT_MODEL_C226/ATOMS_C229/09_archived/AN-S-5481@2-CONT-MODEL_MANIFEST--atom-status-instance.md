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
  - AN-S-5481@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom Status Instance

## Meaning

A Status instance holds a value in the declared Status format.
It uses the format from the Status Property.

## Formal Manifest

```lean
namespace Atom.Header.State

structure Status where
  value : status.value.format

end Atom.Header.State
```
