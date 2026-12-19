---
Atom Family: SPEC
Atom ID: AN-S-5834
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
State:
  Status: active
  Version: 1
---

## Summary

Package Model Address Declaration

## Meaning

The Package Node and Relation endpoints use the same Model address.

## Formal Declaration

```lean
namespace Anechoic.Model

def package_model_address : String :=
  "Graph/Node//Artifact//SSOT//Realization/Structure/Package"

end Anechoic.Model
```
