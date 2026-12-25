---
Atom Family: SPEC
Atom ID: AN-S-5743
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5743@6
  - AN-S-5743@5
  - AN-S-5743@4
  - AN-S-5743@1
  - AN-S-5743@2
  - AN-S-5743@3
State:
  Status: active
  Version: 7
---

## Summary

Ticket Target Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_ticket_target_component_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_ticket_target_endpoint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_ticket_target_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ticket_target_admitted (present component_present endpoint_present : Bool) : Bool :=
  !present || component_present || endpoint_present

def ticket_target_constraint : InstanceConstraint (Bool × Bool × Bool) where
  name := "Target requires a Component ID or Endpoint ID"
  properties := [Atom.Header.Directive.Ticket.target, Atom.Header.Directive.Ticket.Target.component,
    Atom.Header.Directive.Ticket.Target.endpoint]
  holds := fun (present, component_present, endpoint_present) =>
    ticket_target_admitted present component_present endpoint_present = true

end Anechoic.Model
```
