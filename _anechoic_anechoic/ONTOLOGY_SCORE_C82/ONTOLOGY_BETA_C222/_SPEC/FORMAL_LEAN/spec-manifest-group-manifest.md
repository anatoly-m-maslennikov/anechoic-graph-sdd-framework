## Summary

Specification Manifest Group Manifest

## Meaning

The Manifest group contains the Component Manifest and the Model declaration templates.
A Spec Atom selects a concrete Template within the group.

## Formal Manifest

```lean
def spec_manifest_parent : ModelRelationFact :=
  ⟨spec_atom_parent.source ++ "//Manifest", is_narrower_than, spec_atom_parent.source⟩

def entity_manifest_parent : ModelRelationFact :=
  ⟨spec_manifest_parent.source ++ "//Entity Manifest", is_narrower_than, spec_manifest_parent.source⟩
```
