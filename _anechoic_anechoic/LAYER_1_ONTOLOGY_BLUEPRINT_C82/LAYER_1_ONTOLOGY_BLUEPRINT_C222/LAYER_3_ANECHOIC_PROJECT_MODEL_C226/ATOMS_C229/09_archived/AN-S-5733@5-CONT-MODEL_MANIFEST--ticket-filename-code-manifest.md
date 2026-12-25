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
  - AN-S-5733@4
  - AN-S-5733@1
  - AN-S-5733@2
  - AN-S-5733@3
State:
  Status: archived
  Version: 5
---

## Summary

Ticket Filename Code Manifest

## Meaning

Ticket filenames use `T` for Tasks, `A` for Assets, and `I` for Issues.
The Model branch determines the filename code. Navigation labels, Atom IDs, and exact references retain their own meaning.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_asset_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_issue_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_task_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ticket_filename_code_at (address : String) : Option String :=
  [(task_template.ref.name, "T"), (ticket_asset_parent.source, "A"), (ticket_issue_parent.source, "I")].findSome?
    fun (branch, code) =>
      if address == branch || address.startsWith (branch ++ "//") then some code else none

def ticket_filename_code (template : AtomTemplate) : Option String :=
  if template.scope == .ticket then ticket_filename_code_at template.ref.name else none

end Anechoic.Model
```
