---
Atom Family: SPEC
Atom ID: AN-S-5859
Context:
  Template: lifecycle_declaration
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

Project Config Revision Lifecycle Declaration

## Meaning

Project Config Atom revisions follow the same lifecycle as Specification Atom revisions. Both validate the destination revision on the
same transitions.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_role_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_declaration_lifecycle_declaration_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.lifecycle_declaration_specification_atom_revision_lifecycle_declaration
namespace Anechoic.Model

def project_config_revision_lifecycle : LifecycleDeclaration :=
  { specification_atom_revision_lifecycle with atom_role := default_project_config_role }

end Anechoic.Model
```
