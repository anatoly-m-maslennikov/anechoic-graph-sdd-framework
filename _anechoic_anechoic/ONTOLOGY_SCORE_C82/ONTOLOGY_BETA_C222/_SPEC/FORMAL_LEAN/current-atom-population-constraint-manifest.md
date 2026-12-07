# Current Atom Population Constraint Manifest

## Meaning

Ready and Active Specs have separate uniqueness groups.
Tickets and Project Config each use one Current group per Atom ID.

## Formal Manifest

```lean
def atom_statuses_in_uniqueness_scope : AtomFamily → List String
  | .spec | .project_config => ["ready", "active"]
  | .ticket => ["in_queue", "active"]

def current_atom_identity_key (revision : AtomRevision) : Option (AtomFamily × Option String × String) :=
  if revision.status ∈ atom_statuses_in_uniqueness_scope revision.family then
    some (revision.family, if revision.family == .spec then some revision.status else none, revision.atom_id)
  else
    none

def current_atom_uniqueness : PopulationConstraint AtomRevision where
  name := "Unique Current Atom ID by Family and Group"
  holds := fun revisions => (revisions.filterMap current_atom_identity_key).Nodup
```

## Formal Validation

```lean
#guard (population_constraint_validation.check current_atom_uniqueness).isNone

private def sample_revision (family : AtomFamily) (status : String) (version : Nat) :
    AtomRevision := ⟨"AN-EXAMPLE-7", version, family, status⟩

example : current_atom_uniqueness.holds
    [sample_revision .spec "active" 1, sample_revision .spec "ready" 2] := by
  change ([sample_revision .spec "active" 1, sample_revision .spec "ready" 2].filterMap
    current_atom_identity_key).Nodup
  decide

example : ¬ current_atom_uniqueness.holds
    [sample_revision .spec "ready" 1, sample_revision .spec "ready" 2] := by
  change ¬ ([sample_revision .spec "ready" 1, sample_revision .spec "ready" 2].filterMap
    current_atom_identity_key).Nodup
  decide

example : ¬ current_atom_uniqueness.holds
    [sample_revision .ticket "in_queue" 1, sample_revision .ticket "active" 2] := by
  change ¬ ([sample_revision .ticket "in_queue" 1, sample_revision .ticket "active" 2].filterMap
    current_atom_identity_key).Nodup
  decide

example : ¬ current_atom_uniqueness.holds
    [sample_revision .project_config "ready" 1, sample_revision .project_config "active" 2] := by
  change ¬ ([sample_revision .project_config "ready" 1, sample_revision .project_config "active" 2].filterMap
    current_atom_identity_key).Nodup
  decide
```
