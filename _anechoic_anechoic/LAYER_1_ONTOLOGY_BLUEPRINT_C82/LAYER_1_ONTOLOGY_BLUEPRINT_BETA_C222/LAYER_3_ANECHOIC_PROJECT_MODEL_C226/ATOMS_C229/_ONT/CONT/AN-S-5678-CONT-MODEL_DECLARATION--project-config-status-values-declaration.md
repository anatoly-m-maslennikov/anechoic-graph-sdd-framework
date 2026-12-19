---
Atom Family: SPEC
Atom ID: AN-S-5678
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5678@6
  - AN-S-5678@5
  - AN-S-5678@4
  - AN-S-5678@3
  - AN-S-5678@1
  - AN-S-5678@2
State:
  Status: active
  Version: 7
---

## Summary

Project Config Status Values Declaration

## Meaning

Project Config shares the Specification Status groups.
Ready belongs to Preparation through Ready for Activation. Active belongs directly to Current.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_specification_status_values_declaration
namespace Anechoic.Model

def project_config_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  specification_status_groups

end Anechoic.Model
```
