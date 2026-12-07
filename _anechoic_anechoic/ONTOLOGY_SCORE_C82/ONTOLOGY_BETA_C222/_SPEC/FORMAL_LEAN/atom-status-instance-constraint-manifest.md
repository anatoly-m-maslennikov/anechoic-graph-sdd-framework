# Atom Status Instance Constraint Manifest

## Meaning

An Atom's Status must be one of its family's allowed values.
The check combines the base values with the applicable family Manifest.

## Formal Manifest

```lean
def atom_status_groups (family : AtomFamily) (custom_ticket_statuses : List String := []) :
    List (String × Atom.Header.State.StatusGroup) :=
  base_atom_status_groups ++
    (match family with
     | .spec => specification_status_groups
     | .ticket =>
         ticket_status_groups ++ (custom_ticket_statuses.filterMap fun status =>
           if reserved_custom_ticket_statuses.contains status then none else some (status, .current))
     | .project_config => project_config_status_groups)

def allowed_atom_statuses (family : AtomFamily) (custom_ticket_statuses : List String := []) :
    List String :=
  (atom_status_groups family custom_ticket_statuses).map Prod.fst

def atom_status_constraint (custom_ticket_statuses : List String := []) :
    InstanceConstraint (AtomFamily × String) where
  name := "Atom Status by Family"
  properties := [Atom.Header.family, Atom.Header.State.status]
  holds := fun (family, status) => status ∈ allowed_atom_statuses family custom_ticket_statuses
```

## Formal Validation

```lean
example : atom_status_constraint.holds (.project_config, "active") := by
  change "active" ∈ allowed_atom_statuses .project_config
  decide

example : ¬ atom_status_constraint.holds (.project_config, "ready") := by
  change "ready" ∉ allowed_atom_statuses .project_config
  decide

example : ("needs_review", Atom.Header.State.StatusGroup.current) ∈ atom_status_groups .ticket ["needs_review"] := by
  decide

example : "ready" ∉ allowed_atom_statuses .ticket ["ready"] := by
  decide

example : ¬ atom_status_constraint.holds (.spec, "in_queue") := by
  change "in_queue" ∉ allowed_atom_statuses .spec
  decide
```
