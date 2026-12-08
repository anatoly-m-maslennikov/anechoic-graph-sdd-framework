## Summary

General Manifest Template

## Meaning

A Manifest declares a named entry, its direct parent, and the Relation to that parent.
The Model tree uses these declarations. Concern provides navigation.

## Formal Manifest

```lean
structure ManifestAxes where
  authority : String
  ontology_level : String

structure Manifest where
  name : String
  parent : String
  parent_relation : Relation
  axes : ManifestAxes

def Manifest.parent_fact (manifest : Manifest) : ModelRelationFact :=
  let separator := if manifest.parent_relation.name == "IS_CONTAINED_BY" then "/" else "//"
  ⟨manifest.parent ++ separator ++ manifest.name, manifest.parent_relation, manifest.parent⟩
```
