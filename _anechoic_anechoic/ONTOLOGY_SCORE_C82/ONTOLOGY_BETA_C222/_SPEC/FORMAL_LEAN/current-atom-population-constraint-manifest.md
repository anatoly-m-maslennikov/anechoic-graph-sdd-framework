## Summary

Current Atom Population Constraint Manifest

## Formal Manifest

```lean
def atom_statuses_in_uniqueness_scope : AtomFamily → List String
  | .spec | .project_config => ["ready", "active"]
  | .ticket => (ticket_status_groups.filter (fun entry => entry.2 == .current)).map Prod.fst

def current_atom_identity_key (revision : AtomRevision) : Option (AtomFamily × Option String × String) :=
  if revision.status ∈ atom_statuses_in_uniqueness_scope revision.family then
    some (revision.family, if revision.family == .spec then some revision.status else none, revision.atom_id)
  else
    none

def current_atom_uniqueness : PopulationConstraint AtomRevision where
  name := "Unique Current Atom ID by Family and Group"
  holds := fun revisions => (revisions.filterMap current_atom_identity_key).Nodup
```

### Meaning

Ready and Active Specs have separate uniqueness groups.
Tickets use one uniqueness group across all canonical Current Statuses.
Project Config retains its own uniqueness group.
