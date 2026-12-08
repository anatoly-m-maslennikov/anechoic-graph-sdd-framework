## Summary

Specification Manifest Group Manifest

## Meaning

The Manifest group keeps the common parent of Component Manifest and Component Seed Manifest.
A Spec Atom selects a concrete Template within the group.

## Formal Manifest

```lean
def spec_manifest_parent : ModelRelationFact :=
  ⟨spec_atom_parent.source ++ "//Manifest", is_narrower_than, spec_atom_parent.source⟩
```
