---
Atom Family: SPEC
Atom ID: AN-S-5550
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5550@3
  - AN-S-5550@1
  - AN-S-5550@2
State:
  Status: active
  Version: 4
---

## Summary

Git Object ID Format Declaration

## Meaning

A full Git object ID uses lower-case hexadecimal. SHA-1 has 40 characters and SHA-256 has 64. [Git hash transition](https://git-scm.com/docs/hash-function-transition)

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_pattern_declaration_template
namespace Anechoic.Model

def git_object_id_format : PatternDeclaration Nat where
  name := "Git object ID length"
  rules := [40, 64]

def is_git_object_id (value : String) : Bool :=
  git_object_id_format.rules.contains value.length &&
    value.toList.all (fun character => "0123456789abcdef".toList.contains character)

end Anechoic.Model
```
