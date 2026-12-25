---
Atom Family: SPEC
Atom ID: AN-S-5476
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5476@1
State:
  Status: archived
  Version: 2
---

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

def atom_revision_identity_constraint_subject : ModelRelationFact :=
  ⟨atom_revision_uniqueness.name, is_constraint_for, atom_revision.ref.name⟩
```

### Meaning

Each Atom ID and Version pair identifies one revision.
Every lifecycle state participates in this check.
