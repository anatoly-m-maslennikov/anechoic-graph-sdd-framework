## Summary

Atom Manifest

## Meaning

Header and Content are the two root Properties of an Atom.
The Atom takes its identity from Header.Atom ID.

## Formal Manifest

```lean
def atom : Node where
  ref := ⟨"Atom"⟩
  properties := ["Header", "Content"]
  authority := "SSOT"

def atom_parent : ModelRelationFact :=
  ⟨atom.ref.name, is_narrower_than, node_parent.source⟩

def atom_identity : PropertyRef :=
  ⟨some atom.ref, ["Header", "Atom ID"]⟩
```
