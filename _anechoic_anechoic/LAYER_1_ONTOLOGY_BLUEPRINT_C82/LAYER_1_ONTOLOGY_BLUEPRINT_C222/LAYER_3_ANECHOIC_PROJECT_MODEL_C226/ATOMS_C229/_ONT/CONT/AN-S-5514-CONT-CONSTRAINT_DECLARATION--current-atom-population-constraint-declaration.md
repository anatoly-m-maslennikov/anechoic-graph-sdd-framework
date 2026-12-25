---
Atom Family: SPEC
Atom ID: AN-S-5514
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5514@6
  - AN-S-5514@5
  - AN-S-5514@4
  - AN-S-5514@1
  - AN-S-5514@2
  - AN-S-5514@3
State:
  Status: active
  Version: 7
---

## Summary

Current Atom Population Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_revision_identity_population_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_revision_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_status_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_population_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_constraint_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_statuses_in_uniqueness_scope (family : AtomFamily) : List String :=
  match family with
  | .spec | .project_config =>
    atom_statuses_in_group family .ready_for_activation ++ atom_statuses_in_group family .current
  | .ticket => current_ticket_statuses

def current_atom_identity_key (revision : AtomRevision) :
    Option (AtomFamily × Option String × String) :=
  if revision.status ∈ atom_statuses_in_uniqueness_scope revision.family then
    some (revision.family, if revision.family == .spec then some revision.status else none, revision.atom_id)
  else
    none

def current_atom_uniqueness : PopulationConstraint AtomRevision where
  name := "Unique Current Atom ID by Family and Group"
  holds := fun revisions => (revisions.filterMap current_atom_identity_key).Nodup

def current_atom_identity_constraint_subject : ModelRelationFact :=
  ⟨current_atom_uniqueness.name, is_constraint_for, atom_revision.ref.name⟩

end Anechoic.Model
```

### Meaning

Ready and Active Specs have separate uniqueness groups.
Tickets use one uniqueness group across all Current statuses, including Complete.
Project Config retains its own uniqueness group.
