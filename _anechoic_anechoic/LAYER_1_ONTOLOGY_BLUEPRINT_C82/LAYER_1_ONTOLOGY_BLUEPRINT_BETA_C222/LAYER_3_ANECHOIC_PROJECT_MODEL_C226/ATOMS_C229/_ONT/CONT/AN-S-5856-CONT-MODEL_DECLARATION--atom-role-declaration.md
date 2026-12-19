---
Atom Family: SPEC
Atom ID: AN-S-5856
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5856@4
  - AN-S-5856@3
  - AN-S-5856@2
  - AN-S-5856@1
State:
  Status: active
  Version: 5
---

## Summary

Atom Role Declaration

## Meaning

An Atom ID and filename use the uppercase initial of each word in the Atom Role name. The compiled Model rejects Role names that produce the same midfix. A Project Model can add Roles for Project Config. A Project Config Atom declares which Role it uses.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
namespace Anechoic.Model

def specification_atom_role : String := "Specification"

inductive TicketAtomRole where
  | task | issue | asset
  deriving DecidableEq

def TicketAtomRole.all : List TicketAtomRole := [.task, .issue, .asset]

def TicketAtomRole.role_name : TicketAtomRole → String
  | .task => "Task"
  | .issue => "Issue"
  | .asset => "Asset"

def TicketAtomRole.of_role_name (role : String) : Option TicketAtomRole :=
  TicketAtomRole.all.find? (·.role_name == role)

def ticket_atom_roles : List String := TicketAtomRole.all.map TicketAtomRole.role_name

def default_project_config_role : String := "Project Config"

def additional_project_config_roles : List String := []

def project_config_atom_roles : List String :=
  default_project_config_role :: additional_project_config_roles

def atom_roles_by_family : List (AtomFamily × List String) := [
  (.spec, [specification_atom_role]),
  (.project_config, project_config_atom_roles),
  (.ticket, ticket_atom_roles)
]

def atom_role_family (role : String) : Option AtomFamily :=
  (atom_roles_by_family.find? (fun (_, roles) => roles.contains role)).map Prod.fst

def atom_role_names : List String :=
  atom_roles_by_family.flatMap Prod.snd

def role_midfix (name : String) : String :=
  String.ofList ((name.splitOn " ").filterMap (fun word => word.toList.head?.map Char.toUpper))

def role_midfix_has_format (code : String) : Bool :=
  !code.isEmpty && code.toList.all (fun letter => 'A' ≤ letter && letter ≤ 'Z')

def role_midfixes_are_unique (roles : List String) : Bool :=
  let codes := roles.map role_midfix
  codes.all role_midfix_has_format && codes.eraseDups.length == codes.length

#guard role_midfixes_are_unique atom_role_names

end Anechoic.Model
```
