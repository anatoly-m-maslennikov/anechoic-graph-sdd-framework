---
Atom Family: SPEC
Atom ID: AN-S-5859
Context:
  Template: lifecycle_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/OCCU
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5859@5
  - AN-S-5859@4
  - AN-S-5859@3
  - AN-S-5859@2
  - AN-S-5859@1
State:
  Status: active
  Version: 6
---

## Summary

Project Config Revision Lifecycle Manifest

## Meaning

Project Config Atom revisions follow the same lifecycle as Specification Atom revisions. Both validate the destination revision on the
same transitions.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_role_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.lifecycle_manifest_specification_atom_revision_lifecycle_manifest
namespace Anechoic.Model

def project_config_revision_lifecycle : LifecycleManifest :=
  { specification_atom_revision_lifecycle with atom_role := default_project_config_role }

end Anechoic.Model
```
