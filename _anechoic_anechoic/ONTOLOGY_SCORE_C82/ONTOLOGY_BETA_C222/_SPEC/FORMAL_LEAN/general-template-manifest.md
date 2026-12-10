## Summary

General Manifest Template

## Meaning

A Manifest declares a named entry, its direct parent, and the Relation to that parent.
The Model tree uses these declarations. Concern provides navigation.
Model containment and parentage can connect any declared Model entries. The child selects its direct parent and Relation.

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

def model_parentage_separator : String := " IS_PARENT_OF "

def Manifest.parent_fact (manifest : Manifest) : ModelRelationFact :=
  let separator := match manifest.parent_relation.name with
    | "IS_CONTAINED_BY" => "/"
    | "IS_CHILD_OF" => model_parentage_separator
    | "IS_INSTANCE_OF" => "$"
    | _ => "//"
  ⟨manifest.parent ++ separator ++ manifest.name, manifest.parent_relation, manifest.parent⟩
```
