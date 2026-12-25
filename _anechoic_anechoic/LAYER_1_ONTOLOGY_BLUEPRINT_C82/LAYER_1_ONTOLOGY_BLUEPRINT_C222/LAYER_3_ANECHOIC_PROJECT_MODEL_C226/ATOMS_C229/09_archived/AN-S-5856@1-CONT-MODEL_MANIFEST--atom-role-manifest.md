---
Atom Family: SPEC
Atom ID: AN-S-5856
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
State:
  Status: archived
  Version: 1
---

## Summary

Atom Role Manifest

## Meaning

An Atom ID and filename use the uppercase initial of each word in the Atom Role name. The compiled Model rejects Role names that produce the same midfix.

## Formal Manifest

```lean
namespace Anechoic.Model

def atom_role_names : List String :=
  ["Specification", "Project Config", "Task", "Issue", "Asset"]

def role_midfix (name : String) : String :=
  String.ofList ((name.splitOn " ").filterMap (fun word => word.toList.head?.map Char.toUpper))

def role_midfix_has_format (code : String) : Bool :=
  !code.isEmpty && code.toList.all (fun letter => 'A' ≤ letter && letter ≤ 'Z')

def role_midfixes_are_unique (roles : List String) : Bool :=
  let codes := roles.map role_midfix
  codes.all role_midfix_has_format && codes.eraseDups.length == codes.length

#guard role_midfixes_are_unique atom_role_names

end Anechoic.Model
```
