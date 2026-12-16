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
  Version: 10
---

## Summary

Lifecycle Manifest base types

## Meaning

A lifecycle applies to revisions of Atoms with the declared Roles. It declares the initial Status, permitted transitions, and any replacement archival.
The Model validator checks the declaration before use. A transition between status lists excludes moves to the same status.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.validation_manifest_validation_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_role_manifest
namespace Anechoic.Model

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
  atom_roles : List String
  statuses : List String
  initial_status : String
  transitions : List LifecycleTransition

def lifecycle_manifest_validation : Validation .model LifecycleManifest where
  check := fun lifecycle =>
    Validation.require (!lifecycle.atom_roles.isEmpty && decide lifecycle.atom_roles.Nodup &&
      lifecycle.atom_roles.all atom_role_names.contains)
      "A lifecycle must declare one or more distinct Atom Roles from the Model" <|>
    Validation.require (decide lifecycle.statuses.Nodup && lifecycle.statuses.all (fun status =>
      !status.trimAscii.isEmpty)) "Lifecycle Status names must be distinct and nonblank" <|>
    Validation.require (lifecycle.statuses.contains lifecycle.initial_status)
      "The initial Status must belong to the lifecycle" <|>
    Validation.require (lifecycle.transitions.all (fun edge =>
      edge.from_status != edge.to_status && lifecycle.statuses.contains edge.from_status &&
      lifecycle.statuses.contains edge.to_status)) "Transitions must use distinct declared Statuses" <|>
    Validation.require (decide (lifecycle.transitions.map (fun edge =>
      (edge.from_status, edge.to_status))).Nodup) "A Status transition can be declared only once"

end Anechoic.Model
```
