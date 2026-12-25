---
Atom Family: SPEC
Atom ID: AN-S-5653
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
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
  Status: archived
  Version: 12
---

## Summary

Lifecycle Manifest base types

## Meaning

An Atom Revision is the artifact governed by the lifecycle.
The Atom declares its Family, Role, and allowed Statuses. The lifecycle declares the initial group and permitted group transitions for revisions of Atoms with the selected Roles.
The Model validator checks the declaration before use. A transition resolves through group membership and excludes moves to the same Status.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.validation_manifest_validation_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_role_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_status_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_manifest_atom_revision_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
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

structure LifecycleManifest where
  artifact : NodeRef
  atom_roles : List String
  initial_group : Atom.Header.Revision.StatusGroup
  transitions : List LifecycleGroupTransition

def lifecycle_manifest_validation : Validation .model LifecycleManifest where
  check := fun lifecycle =>
    let families := atom_roles_by_family.filter fun (_, roles) => roles.any lifecycle.atom_roles.contains
    let status_pairs : List (List (Atom.Header.Revision.StatusGroup × Atom.Header.Revision.StatusGroup)) :=
      families.map fun (family, _) =>
        let statuses := atom_status_groups family
        statuses.flatMap fun (source, source_group) =>
          statuses.filterMap fun (target, target_group) =>
            if source == target then none else some (source_group, target_group)
    Validation.require (lifecycle.artifact == atom_revision.ref)
      "The artifact governed by this lifecycle must be an Atom Revision" <|>
    Validation.require (!lifecycle.atom_roles.isEmpty && decide lifecycle.atom_roles.Nodup &&
      lifecycle.atom_roles.all atom_role_names.contains)
      "A lifecycle must declare one or more distinct Atom Roles from the Model" <|>
    Validation.require (lifecycle.initial_group == .editing && families.all fun (family, _) =>
      (atom_statuses_in_group family lifecycle.initial_group).length == 1)
      "The initial group must be Editing and identify exactly one Status per Atom family" <|>
    Validation.require (status_pairs.all fun pairs => lifecycle.transitions.all fun rule =>
      pairs.any fun (source, target) => rule.matches source target)
      "Each group transition must match a pair of distinct Statuses for each applicable Atom family" <|>
    Validation.require (status_pairs.all fun pairs => pairs.all fun (source, target) =>
      match lifecycle.transitions.filter (fun rule => rule.matches source target) with
      | [] => true
      | [_] => source.allows_move target
      | _ => false)
      "Each Status move must go forward or stay within Current and match at most one group transition"

end Anechoic.Model
```
