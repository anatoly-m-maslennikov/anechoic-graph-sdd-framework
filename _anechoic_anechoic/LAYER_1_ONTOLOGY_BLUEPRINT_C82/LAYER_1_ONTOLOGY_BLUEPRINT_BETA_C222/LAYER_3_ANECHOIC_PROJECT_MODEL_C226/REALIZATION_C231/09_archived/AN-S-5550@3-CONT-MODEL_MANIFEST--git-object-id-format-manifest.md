---
Atom Family: SPEC
Atom ID: AN-S-5550
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5550@1
  - AN-S-5550@2
State:
  Status: archived
  Version: 3
---

## Summary

Git Object ID Format Manifest

## Meaning

A full Git object ID uses lower-case hexadecimal. SHA-1 has 40 characters and SHA-256 has 64. [Git hash transition](https://git-scm.com/docs/hash-function-transition)

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5668
def git_object_id_format : PatternManifest Nat where
  name := "Git object ID length"
  rules := [40, 64]

def is_git_object_id (value : String) : Bool :=
  git_object_id_format.rules.contains value.length &&
    value.toList.all (fun character => "0123456789abcdef".toList.contains character)
```
