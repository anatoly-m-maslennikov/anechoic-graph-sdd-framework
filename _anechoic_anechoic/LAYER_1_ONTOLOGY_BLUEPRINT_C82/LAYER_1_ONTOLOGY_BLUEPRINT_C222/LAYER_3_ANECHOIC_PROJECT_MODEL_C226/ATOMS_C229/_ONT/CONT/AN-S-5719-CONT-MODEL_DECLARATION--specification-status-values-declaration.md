---
Atom Family: SPEC
Atom ID: AN-S-5719
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5719@5
  - AN-S-5719@4
  - AN-S-5719@3
  - AN-S-5719@1
  - AN-S-5719@2
State:
  Status: active
  Version: 6
---

## Summary

Specification Status Values Declaration

## Meaning

Ready belongs to Ready for Activation under Preparation. Active belongs directly to Current.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
namespace Anechoic.Model

-- AN-S-4913@7
def specification_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  [("ready", .ready_for_activation), ("active", .current)]

end Anechoic.Model
```
