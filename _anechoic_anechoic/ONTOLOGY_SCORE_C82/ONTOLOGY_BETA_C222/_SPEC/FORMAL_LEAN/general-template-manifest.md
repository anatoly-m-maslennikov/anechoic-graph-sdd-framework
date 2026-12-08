# General Manifest Template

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

## Formal Validation

```lean
def manifest_validation : Validation .model Manifest where
  check := fun manifest =>
    Validation.require (!manifest.name.trimAscii.isEmpty && !manifest.name.contains '/')
      "Manifest name must be one nonblank label" <|>
    Validation.require (!manifest.parent.trimAscii.isEmpty) "Manifest parent must not be blank" <|>
    Validation.require (authority_values.contains manifest.axes.authority)
      "Manifest Authority must be SSOT or Derived" <|>
    Validation.require (["Model", "Project"].contains manifest.axes.ontology_level)
      "Manifest Ontology Level must be Model or Project" <|>
    Validation.require (["IS_CONTAINED_BY", "IS_NARROWER_THAN"].contains manifest.parent_relation.name)
      "Manifest parent relation must be containment or narrowing"
```
