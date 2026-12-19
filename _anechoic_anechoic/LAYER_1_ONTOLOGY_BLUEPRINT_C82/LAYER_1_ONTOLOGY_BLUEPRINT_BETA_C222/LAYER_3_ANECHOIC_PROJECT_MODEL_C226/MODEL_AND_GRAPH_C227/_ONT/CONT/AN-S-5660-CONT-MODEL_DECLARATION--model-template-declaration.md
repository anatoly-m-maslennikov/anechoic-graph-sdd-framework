---
Atom Family: SPEC
Atom ID: AN-S-5660
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5660@2
  - AN-S-5660@1
State:
  Status: active
  Version: 3
---

## Summary

Model Template Declaration

## Meaning

A Model declares a name and a stable Model address.
Its branches refer to that address.

## Formal Declaration

```lean
namespace Anechoic.Model

structure Model where
  name : String
  address : String

end Anechoic.Model
```
