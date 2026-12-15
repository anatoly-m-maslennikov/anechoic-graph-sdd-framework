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
  - AN-S-5717@4
  - AN-S-5717@1
  - AN-S-5717@2
  - AN-S-5717@3
State:
  Status: archived
  Version: 5
---

## Summary

Spec Revision Lifecycle Manifest

## Meaning

Spec revisions start in Draft and move forward.
Ready is Future and Active is Current.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_status_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_specification_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def spec_revision_lifecycle : LifecycleManifest where
  subject := spec_atom_family.1.name
  statuses := allowed_atom_statuses .spec
  initial_status := "draft"
  transitions := [
    ⟨"draft", "ready", .promote, true⟩,
    ⟨"ready", "active", .promote, false⟩,
    ⟨"draft", "active", .promote, true⟩,
    ⟨"active", "archived", .change_status, false⟩,
    ⟨"draft", "archived", .change_status, true⟩
  ]

end Anechoic.Model
```
