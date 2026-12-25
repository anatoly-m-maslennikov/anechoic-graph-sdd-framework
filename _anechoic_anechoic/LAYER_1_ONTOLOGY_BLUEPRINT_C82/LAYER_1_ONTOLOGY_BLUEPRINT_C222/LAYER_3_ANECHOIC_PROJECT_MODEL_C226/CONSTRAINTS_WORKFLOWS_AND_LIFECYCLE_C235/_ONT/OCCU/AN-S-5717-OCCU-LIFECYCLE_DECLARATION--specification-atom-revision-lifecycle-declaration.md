---
Atom Family: SPEC
Atom ID: AN-S-5717
Context:
  Template: lifecycle_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/OCCU
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5717@11
  - AN-S-5717@10
  - AN-S-5717@9
  - AN-S-5717@8
  - AN-S-5717@7
  - AN-S-5717@6
  - AN-S-5717@5
  - AN-S-5717@4
  - AN-S-5717@1
  - AN-S-5717@2
  - AN-S-5717@3
State:
  Status: active
  Version: 12
---

## Summary

Specification Atom Revision Lifecycle Declaration

## Meaning

Specification Atom revisions start in Draft and move forward.
Ready belongs to Preparation, and Active belongs to Current. A revision can move to Archived from either group.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_role_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_revision_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_declaration_lifecycle_declaration_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

def specification_atom_revision_lifecycle : LifecycleDeclaration where
  artifact := atom_revision.ref
  atom_role := specification_atom_role
  initial_group := .editing
  transitions := [
    { from_group := .editing, to_group := .ready_for_activation, archive_replaced_revisions := true },
    { from_group := .preparation, to_group := .current, archive_replaced_revisions := true },
    { from_group := .preparation, to_group := .archived },
    { from_group := .current, to_group := .archived }
  ]

end Anechoic.Model
```
