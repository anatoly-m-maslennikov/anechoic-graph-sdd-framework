## Summary

Component Manifest

## Meaning

A Component has identity, ordering, and architecture Properties.
The Component ID selects the Active Spec Atom for each architecture section.
The Component Manifest carries Boundaries and Contract. The Solution Atom carries Solution.

## Formal Manifest

```lean
def component : Node where
  ref := ⟨"Component"⟩
  properties := ["Name", "ID", "Ordering", "Layer", "Execution", "Language", "Boundaries", "Contract", "Solution", "Endpoints"]
  authority := "SSOT"

def component_parent : ModelRelationFact :=
  ⟨component.ref.name, is_narrower_than, node_parent.source⟩

def component_property_relations : List ModelRelationFact :=
  component.properties.map fun name =>
    ⟨name, is_property_of, component.ref.name⟩
```
