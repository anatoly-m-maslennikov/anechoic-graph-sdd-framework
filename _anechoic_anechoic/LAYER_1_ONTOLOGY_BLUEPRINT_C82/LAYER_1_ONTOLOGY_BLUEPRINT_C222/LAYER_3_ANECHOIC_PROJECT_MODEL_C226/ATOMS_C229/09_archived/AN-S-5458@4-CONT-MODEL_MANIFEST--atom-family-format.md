---
Atom Family: SPEC
Atom ID: AN-S-5458
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5458@3
  - AN-S-5458@2
  - AN-S-5458@1
State:
  Status: archived
  Version: 4
---

## Summary

Atom Family Format

## Meaning

The format has one value per Atom family.
It maps family values to source markers. Role abbreviations use the initial of each word in the Role name.

## Formal Manifest

```lean
namespace Anechoic.Model

inductive AtomFamily where
  | spec | ticket | project_config
  deriving DecidableEq, Repr

def AtomFamily.marker : AtomFamily → String
  | .spec => "SPEC"
  | .ticket => "TKT"
  | .project_config => "PROJECT_CONFIG"

def role_abbreviation (name : String) : String :=
  String.ofList ((name.splitOn " ").filterMap (fun word => word.toList.head?))

end Anechoic.Model
```
