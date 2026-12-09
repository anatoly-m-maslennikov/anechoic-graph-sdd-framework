## Summary

Atom Revision Manifest

## Meaning

An Atom Revision is one version of an Atom.
It uses the Atom’s Properties.

## Formal Manifest

```lean
def atom_revision : Node where
  ref := ⟨atom.ref.name ++ "//Atom Revision"⟩
  properties := []
  authority := "SSOT"

def atom_revision_parent : ModelRelationFact :=
  ⟨atom_revision.ref.name, is_narrower_than, atom.ref.name⟩
```
