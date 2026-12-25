---
Atom Family: SPEC
Atom ID: AN-S-5739
Context:
  Template: lifecycle_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/OCCU
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5739@15
  - AN-S-5739@14
  - AN-S-5739@13
  - AN-S-5739@12
  - AN-S-5739@11
  - AN-S-5739@10
  - AN-S-5739@9
  - AN-S-5739@8
  - AN-S-5739@7
  - AN-S-5739@6
  - AN-S-5739@5
  - AN-S-5739@4
  - AN-S-5739@1
  - AN-S-5739@2
  - AN-S-5739@3
State:
  Status: active
  Version: 16
---

## Summary

Task Atom Revision Lifecycle Declaration

## Meaning

Task Atom revisions start in Draft. Their Statuses follow the Task Role. They use the shared Ticket group transitions. An unfinished descendant does not prevent Archive, and Archive preserves descendant statuses.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_role_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_revision_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_declaration_lifecycle_declaration_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_declaration_atom_revision_lifecycle_rules
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

def task_atom_revision_lifecycle : LifecycleDeclaration where
  artifact := atom_revision.ref
  atom_role := TicketAtomRole.task.role_name
  initial_group := .editing
  transitions := ticket_atom_revision_transitions

end Anechoic.Model
```
