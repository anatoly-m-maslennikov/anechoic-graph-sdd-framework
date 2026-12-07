# Atom Revision Identity Population Constraint Manifest

## Meaning

Each Atom ID and Version pair identifies one revision.
Every lifecycle state participates in this check.

## Formal Manifest

```lean
structure AtomRevision where
  atom_id : String
  version : Nat
  family : AtomFamily
  status : String

def atom_revision_uniqueness : PopulationConstraint AtomRevision where
  name := "Unique Atom ID and Version"
  holds := fun revisions => (revisions.map fun revision => (revision.atom_id, revision.version)).Nodup
```

## Formal Validation

```lean
#guard (population_constraint_validation.check atom_revision_uniqueness).isNone

example : ¬ atom_revision_uniqueness.holds
    [sample_revision .spec "draft" 1, sample_revision .spec "archived" 1] := by
  change ¬ ([sample_revision .spec "draft" 1, sample_revision .spec "archived" 1].map
    (fun revision => (revision.atom_id, revision.version))).Nodup
  decide
```
