---
Atom Family: SPEC
Atom ID: AN-S-5862
Context:
  Template: lifecycle_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/OCCU
Relations:
  IS_CONTAINED_BY: C235
State:
  Status: active
  Version: 1
---

## Summary

Asset Atom Revision Lifecycle Manifest

## Meaning

Asset Atom revisions start in Draft. Their Statuses follow the Asset Role. They use the shared Ticket group transitions.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_role_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_manifest_atom_revision_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_atom_revision_lifecycle_rules
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
namespace Anechoic.Model
open Anechoic.RelationModel

def asset_atom_revision_lifecycle : LifecycleManifest where
  artifact := atom_revision.ref
  atom_role := TicketAtomRole.asset.role_name
  initial_group := .editing
  transitions := ticket_atom_revision_transitions

end Anechoic.Model
```
