## Summary

Atom Revision Identity Population Constraint Manifest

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

### Meaning

Each Atom ID and Version pair identifies one revision.
Every lifecycle state participates in this check.
