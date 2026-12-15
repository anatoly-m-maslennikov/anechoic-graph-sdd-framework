---
Atom Family: SPEC
Atom ID: AN-S-5735
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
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
  Status: archived
  Version: 11
---

## Summary

Ticket Navigation Label Instance Constraint Manifest

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_ticket_label_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_atom_family_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.property_manifest_atom_header_context_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_template_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_filename_code_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ticket_navigation_label_admitted (family : AtomFamily) (template label : Option String) : Bool :=
  match label with
  | none =>
    !(family == .ticket && template.any fun token =>
      ticket_templates.any fun selected => selected.accepts token && ticket_role selected == some "Task")
  | some text =>
    family == .ticket && template.any fun token =>
      ticket_templates.any fun selected =>
        selected.accepts token && (ticket_role selected).any (fun role =>
          role == "Issue" || (role == "Task" && !text.trimAscii.isEmpty))

def ticket_navigation_label_constraint : InstanceConstraint (AtomFamily × Option String × Option String) where
  name := "Navigation Label by Ticket Template"
  properties := [Atom.Header.Identity.role, Atom.Header.Directive.template, Atom.Header.Directive.Ticket.label]
  holds := fun (family, template, label) => ticket_navigation_label_admitted family template label = true

end Anechoic.Model
```

### Meaning

Tasks require a nonblank String label at every nesting depth. Issue labels are optional.
