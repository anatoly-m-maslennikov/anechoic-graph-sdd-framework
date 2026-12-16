---
Atom Family: SPEC
Atom ID: AN-S-5739
Context:
  Template: lifecycle_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/OCCU
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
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
  Status: archived
  Version: 15
---

## Summary

Ticket Revision Lifecycle Manifest

## Meaning

Revisions of Task, Issue, and Asset Atoms start in Draft. Each status move names its destination.
They can move between applicable Current statuses, including reopening from Complete.
Direct Archive ends the lifecycle even when there is no successor.
A Task can move to Archived while its descendants are unfinished. The move leaves their statuses unchanged.
Use the same Current group for Ticket transitions and uniqueness.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_role_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_manifest_atom_revision_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
namespace Anechoic.Model
open Anechoic.RelationModel

def ticket_revision_lifecycle : LifecycleManifest where
  artifact := atom_revision.ref
  atom_roles := ticket_atom_roles
  initial_group := .editing
  transitions := [
    { from_group := .editing, to_group := .current, archive_replaced_revisions := true },
    { from_group := .current, to_group := .current },
    { from_group := .editing, to_group := .archived },
    { from_group := .current, to_group := .archived }
  ]

end Anechoic.Model
```
