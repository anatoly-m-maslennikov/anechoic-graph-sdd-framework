---
Atom Family: SPEC
Atom ID: AN-S-5678
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5678@4
  - AN-S-5678@3
  - AN-S-5678@1
  - AN-S-5678@2
State:
  Status: archived
  Version: 5
---

## Summary

Project Config Status Values Manifest

## Meaning

Active is the Current Project Config status.
Project Config also receives the base Status values.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
namespace Anechoic.Model

-- AN-S-4915@4
def project_config_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  [("active", .current)]

end Anechoic.Model
```
