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
  Version: 11
---

## Summary

Lifecycle Manifest base types

## Meaning

An Atom Revision is the artifact governed by the lifecycle.
The Atom declares its Family, Role, and allowed Statuses. The lifecycle declares the initial Status and permitted transitions for revisions of Atoms with the selected Roles.
The Model validator checks the declaration before use. A transition between status lists excludes moves to the same status.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.validation_manifest_validation_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_role_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_status_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_manifest_atom_revision_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure LifecycleTransition where
  from_status : String
  to_status : String
  archive_replaced_revisions : Bool := false
  deriving DecidableEq, Repr

def LifecycleTransition.between (from_statuses to_statuses : List String)
    (archive_replaced_revisions : Bool := false) : List LifecycleTransition :=
  from_statuses.flatMap fun from_status =>
    to_statuses.filterMap fun to_status =>
      if from_status == to_status then none
      else some { from_status, to_status, archive_replaced_revisions }

structure LifecycleManifest where
  artifact : NodeRef
  atom_roles : List String
  initial_status : String
  transitions : List LifecycleTransition

def lifecycle_manifest_validation : Validation .model LifecycleManifest where
  check := fun lifecycle =>
    let families := atom_roles_by_family.filter fun (_, roles) => roles.any lifecycle.atom_roles.contains
    let status_allowed := fun status => families.all fun (family, _) =>
      (allowed_atom_statuses family).contains status
    Validation.require (lifecycle.artifact == atom_revision.ref)
      "The artifact governed by this lifecycle must be an Atom Revision" <|>
    Validation.require (!lifecycle.atom_roles.isEmpty && decide lifecycle.atom_roles.Nodup &&
      lifecycle.atom_roles.all atom_role_names.contains)
      "A lifecycle must declare one or more distinct Atom Roles from the Model" <|>
    Validation.require (status_allowed lifecycle.initial_status)
      "The initial Status must be allowed by the Atom Model" <|>
    Validation.require (lifecycle.transitions.all (fun edge =>
      edge.from_status != edge.to_status && status_allowed edge.from_status && status_allowed edge.to_status))
      "Transitions must use distinct Statuses allowed by the Atom Model" <|>
    Validation.require (decide (lifecycle.transitions.map (fun edge =>
      (edge.from_status, edge.to_status))).Nodup) "A Status transition can be declared only once"

end Anechoic.Model
```
