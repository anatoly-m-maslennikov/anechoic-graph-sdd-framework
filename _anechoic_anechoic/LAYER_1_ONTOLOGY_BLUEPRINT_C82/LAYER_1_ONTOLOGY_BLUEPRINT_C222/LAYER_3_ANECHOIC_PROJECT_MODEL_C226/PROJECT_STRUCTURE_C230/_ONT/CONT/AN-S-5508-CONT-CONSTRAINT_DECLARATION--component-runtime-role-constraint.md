---
Atom Family: SPEC
Atom ID: AN-S-5508
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5508@5
  - AN-S-5508@4
  - AN-S-5508@1
  - AN-S-5508@2
  - AN-S-5508@3
State:
  Status: active
  Version: 6
---

## Summary

Component Runtime Role Constraint

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_declaration_execution_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_declaration_component_runtime_role_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component_runtime_role_constraint : InstanceConstraint (String × Option String) where
  name := "Root Runtime owns or coordinates processes"
  properties := [Component.Parameters.execution, Component.Parameters.runtime_role]
  holds := fun (execution, role) => role.isSome → execution = "Process" ∨ execution = "Multi-Process"

end Anechoic.Model
```

### Meaning

A Root Runtime can own one process or coordinate multiple child processes.
An In-Process Component cannot carry the Root Runtime role.
