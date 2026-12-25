---
Atom Family: SPEC
Atom ID: AN-S-5717
Context:
  Template: lifecycle_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/OCCU
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5717@6
  - AN-S-5717@5
  - AN-S-5717@4
  - AN-S-5717@1
  - AN-S-5717@2
  - AN-S-5717@3
State:
  Status: archived
  Version: 7
---

## Summary

Specification Atom Revision Lifecycle Manifest

## Meaning

Specification Atom revisions start in Draft and move forward.
Ready is Future and Active is Current. Draft, Ready, and Active can each move to Archived.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_status_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_specification_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def specification_atom_revision_lifecycle : LifecycleManifest where
  subject := spec_atom_parent.source
  statuses := allowed_atom_statuses .spec
  initial_status := "draft"
  transitions := [
    { from_status := "draft", to_status := "ready", archive_replaced_revisions := true },
    { from_status := "draft", to_status := "active", archive_replaced_revisions := true },
    { from_status := "ready", to_status := "active", archive_replaced_revisions := true }
  ] ++ (["draft", "ready", "active"].map fun source => { from_status := source, to_status := "archived" })

end Anechoic.Model
```
