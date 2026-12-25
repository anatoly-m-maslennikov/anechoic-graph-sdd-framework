---
Atom Family: SPEC
Atom ID: AN-S-5653
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5653@12
  - AN-S-5653@11
  - AN-S-5653@10
  - AN-S-5653@9
  - AN-S-5653@8
  - AN-S-5653@7
  - AN-S-5653@6
  - AN-S-5653@5
  - AN-S-5653@4
  - AN-S-5653@3
  - AN-S-5653@1
  - AN-S-5653@2
State:
  Status: active
  Version: 13
---

## Summary

Lifecycle Declaration base types

## Meaning

An Atom Revision is the artifact governed by the lifecycle.
The Atom declares its Family, Role, and allowed Statuses. Each lifecycle declares its initial group and group transitions for one Atom Role.
The Model validator checks the declaration before use. A transition resolves through group membership and excludes moves to the same Status.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.validation_declaration_validation_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_role_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_status_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_revision_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure LifecycleTransition where
  from_status : String
  to_status : String
  archive_replaced_revisions : Bool := false
  deriving DecidableEq, Repr

structure LifecycleGroupTransition where
  from_group : Atom.Header.Revision.StatusGroup
  to_group : Atom.Header.Revision.StatusGroup
  archive_replaced_revisions : Bool := false
  deriving DecidableEq

def LifecycleGroupTransition.matches (rule : LifecycleGroupTransition)
    (source target : Atom.Header.Revision.StatusGroup) : Bool :=
  source.is_within rule.from_group && target.is_within rule.to_group

structure LifecycleDeclaration where
  artifact : NodeRef
  atom_role : String
  initial_group : Atom.Header.Revision.StatusGroup
  transitions : List LifecycleGroupTransition

def lifecycle_declaration_validation : Validation .model LifecycleDeclaration where
  check := fun lifecycle =>
    let statuses := atom_status_groups_for_role lifecycle.atom_role
    let status_pairs := statuses.flatMap fun (source, source_group) =>
      statuses.filterMap fun (target, target_group) =>
        if source == target then none else some (source_group, target_group)
    Validation.require (lifecycle.artifact == atom_revision.ref)
      "The artifact governed by this lifecycle must be an Atom Revision" <|>
    Validation.require (atom_role_names.contains lifecycle.atom_role)
      "A lifecycle must declare one Atom Role from the Model" <|>
    Validation.require (lifecycle.initial_group == .editing &&
      (statuses.filter (fun (_, group) => group.is_within lifecycle.initial_group)).length == 1)
      "The initial group must be Editing and identify exactly one Status for the Atom Role" <|>
    Validation.require (lifecycle.transitions.all fun rule =>
      status_pairs.any fun (source, target) => rule.matches source target)
      "Each group transition must match a pair of distinct Statuses for the Atom Role" <|>
    Validation.require (status_pairs.all fun (source, target) =>
      match lifecycle.transitions.filter (fun rule => rule.matches source target) with
      | [] => true
      | [_] => source.allows_move target
      | _ => false)
      "Each Status move must go forward or stay within Current and match at most one group transition"

end Anechoic.Model
```
