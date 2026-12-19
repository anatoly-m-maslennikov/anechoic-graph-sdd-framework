---
Atom Family: SPEC
Atom ID: AN-S-5443
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5443@7
  - AN-S-5443@6
  - AN-S-5443@5
  - AN-S-5443@4
  - AN-S-5443@1
  - AN-S-5443@2
  - AN-S-5443@3
State:
  Status: active
  Version: 8
---

## Summary

Atom Context Role Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_asset_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_project_config_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_specification_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_ticket_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_atom_family_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.property_declaration_atom_header_context_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_context_roles : List PropertyDeclaration :=
  [Atom.Header.Directive.specification, Atom.Header.Directive.ticket, Atom.Header.Directive.asset,
   Atom.Header.Directive.project_config]

def atom_context_role (family : AtomFamily) (is_asset : Bool) : PropertyDeclaration :=
  match family with
  | .spec => Atom.Header.Directive.specification
  | .ticket => if is_asset then Atom.Header.Directive.asset else Atom.Header.Directive.ticket
  | .project_config => Atom.Header.Directive.project_config

def atom_context_roles_admitted (family : AtomFamily) (is_asset : Bool) (groups : List PropertyRef) : Bool :=
  groups.all (fun group => group == (atom_context_role family is_asset).ref)

def atom_context_role_constraint : InstanceConstraint (AtomFamily × Bool × List PropertyRef) where
  name := "Use only the Atom role's Context"
  properties := [Atom.Header.Identity.role, Atom.Header.Directive.template,
    Atom.Header.Directive.specification, Atom.Header.Directive.ticket, Atom.Header.Directive.asset,
    Atom.Header.Directive.project_config]
  holds := fun (family, is_asset, groups) => atom_context_roles_admitted family is_asset groups = true

end Anechoic.Model
```
