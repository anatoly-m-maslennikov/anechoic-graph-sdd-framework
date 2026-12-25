---
Atom Family: SPEC
Atom ID: AN-S-5514
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5514@4
  - AN-S-5514@1
  - AN-S-5514@2
  - AN-S-5514@3
State:
  Status: archived
  Version: 5
---

## Summary

Current Atom Population Constraint Manifest

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_revision_identity_population_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_manifest_atom_revision_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_status_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_population_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_constraint_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_statuses_in_uniqueness_scope (family : AtomFamily) (custom_ticket_statuses : List String := []) :
    List String :=
  match family with
  | .spec | .project_config => ["ready", "active"]
  | .ticket => current_ticket_statuses custom_ticket_statuses

def current_atom_identity_key (revision : AtomRevision) (custom_ticket_statuses : List String := []) :
    Option (AtomFamily × Option String × String) :=
  if revision.status ∈ atom_statuses_in_uniqueness_scope revision.family custom_ticket_statuses then
    some (revision.family, if revision.family == .spec then some revision.status else none, revision.atom_id)
  else
    none

def current_atom_uniqueness (custom_ticket_statuses : List String := []) : PopulationConstraint AtomRevision where
  name := "Unique Current Atom ID by Family and Group"
  holds := fun revisions => (revisions.filterMap (fun revision =>
    current_atom_identity_key revision custom_ticket_statuses)).Nodup

def current_atom_identity_constraint_subject : ModelRelationFact :=
  ⟨current_atom_uniqueness.name, is_constraint_for, atom_revision.ref.name⟩

end Anechoic.Model
```

### Meaning

Ready and Active Specs have separate uniqueness groups.
Tickets use one uniqueness group across all Current Statuses in the effective Model.
Project Config retains its own uniqueness group.
