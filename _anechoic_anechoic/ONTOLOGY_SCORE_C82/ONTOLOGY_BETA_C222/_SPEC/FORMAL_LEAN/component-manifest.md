## Summary

Component Manifest

## Meaning

A Component has identity, a direct Parent, Parameters, and Relations.
Its Relations link to Active Spec sections and owned API Endpoints.

## Formal Manifest

```lean
def component : Node where
  ref := ⟨"Component"⟩
  properties := ["ID", "Name", "Parent", "Parameters", "Relations"]
  authority := "SSOT"

def component_parent : ModelRelationFact :=
  ⟨component.ref.name, is_narrower_than, node_parent.source⟩

def component_property_relations : List ModelRelationFact :=
  component.properties.map fun name =>
    ⟨name, is_property_of, component.ref.name⟩
```
