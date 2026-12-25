---
Atom Family: SPEC
Atom ID: AN-S-5735
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5735@11
  - AN-S-5735@10
  - AN-S-5735@9
  - AN-S-5735@8
  - AN-S-5735@7
  - AN-S-5735@6
  - AN-S-5735@5
  - AN-S-5735@4
  - AN-S-5735@1
  - AN-S-5735@2
  - AN-S-5735@3
State:
  Status: active
  Version: 12
---

## Summary

Ticket Navigation Label Instance Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_ticket_label_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_atom_family_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.property_declaration_atom_header_context_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_template_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_filename_code_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ticket_role_label_admitted (family : AtomFamily) (role label : Option String) : Bool :=
  match label with
  | none => !(family == .ticket && role == some "Task")
  | some text =>
    family == .ticket && (role == some "Issue" || (role == some "Task" && !text.trimAscii.isEmpty))

def ticket_navigation_label_admitted (family : AtomFamily) (template label : Option String) : Bool :=
  let role := template.bind (fun token => (ticket_templates.find? (·.accepts token)).bind ticket_role)
  ticket_role_label_admitted family role label

def ticket_navigation_label_constraint : InstanceConstraint (AtomFamily × Option String × Option String) where
  name := "Navigation Label by Ticket Template"
  properties := [Atom.Header.Identity.role, Atom.Header.Directive.template, Atom.Header.Directive.Ticket.label]
  holds := fun (family, template, label) => ticket_navigation_label_admitted family template label = true

end Anechoic.Model
```

### Meaning

Tasks require a nonblank String label at every nesting depth. Issue labels are optional.
