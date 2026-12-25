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
State:
  Status: archived
  Version: 1
---

## Summary

Project Config Revision Lifecycle Manifest

## Meaning

Project Config revisions follow the Specification lifecycle with their
own family identity. Both validate the destination revision on the
same transitions.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_project_config_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.lifecycle_manifest_spec_revision_lifecycle_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def project_config_revision_lifecycle : LifecycleManifest :=
  { spec_revision_lifecycle with subject := project_config_atom_family.1.name }

end Anechoic.Model
```
