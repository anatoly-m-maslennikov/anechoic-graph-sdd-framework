---
Atom Family: SPEC
Atom ID: AN-S-5508
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5508@4
  - AN-S-5508@1
  - AN-S-5508@2
  - AN-S-5508@3
State:
  Status: active
  Version: 5
---

## Summary

Component Runtime Role Constraint

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_execution_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_manifest_component_runtime_role_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component_runtime_role_constraint : InstanceConstraint (String × Option String) where
  name := "Root Runtime runs in its own process"
  properties := [Component.Parameters.execution, Component.Parameters.runtime_role]
  holds := fun (execution, role) => role.isSome → execution = "Process"

end Anechoic.Model
```

### Meaning

Only a Component that runs in a Process can carry the Root Runtime role.
