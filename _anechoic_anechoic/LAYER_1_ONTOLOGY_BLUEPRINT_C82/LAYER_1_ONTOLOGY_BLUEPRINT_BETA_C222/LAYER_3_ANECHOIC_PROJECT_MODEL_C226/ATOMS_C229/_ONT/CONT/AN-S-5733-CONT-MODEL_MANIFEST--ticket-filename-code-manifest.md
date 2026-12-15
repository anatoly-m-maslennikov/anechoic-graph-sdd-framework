---
Atom Family: SPEC
Atom ID: AN-S-5733
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5733@5
  - AN-S-5733@4
  - AN-S-5733@1
  - AN-S-5733@2
  - AN-S-5733@3
State:
  Status: active
  Version: 6
---

## Summary

Ticket Filename Code Manifest

## Meaning

The Model branch determines the Ticket Role. The filename code uses the Role’s uppercase initials. Navigation labels do not affect the code.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_asset_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_issue_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_task_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_role_manifest
namespace Anechoic.Model
open Anechoic.RelationModel

def ticket_role_at (address : String) : Option String :=
  [(task_template.ref.name, "Task"), (ticket_asset_parent.source, "Asset"),
    (ticket_issue_parent.source, "Issue")].findSome? fun (branch, role) =>
      if address == branch || address.startsWith (branch ++ "//") then some role else none

def ticket_role (template : AtomTemplate) : Option String :=
  if template.scope == .ticket then ticket_role_at template.ref.name else none

def ticket_filename_code_at (address : String) : Option String :=
  (ticket_role_at address).map role_midfix

def ticket_filename_code (template : AtomTemplate) : Option String :=
  (ticket_role template).map role_midfix

end Anechoic.Model
```
