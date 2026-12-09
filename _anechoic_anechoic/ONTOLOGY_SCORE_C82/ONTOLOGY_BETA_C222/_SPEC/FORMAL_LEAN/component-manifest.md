## Summary

Component Manifest

## Meaning

A Component has identity, ordering, and Relations.
Its derived HAS_FORMAL_SPEC edges point to sections of Active Spec Atoms.

## Formal Manifest

```lean
def component : Node where
  ref := ⟨"Component"⟩
  properties := ["Name", "ID", "Ordering", "Layer", "Execution", "Language", "Relations", "Endpoints"]
  authority := "SSOT"

def component_parent : ModelRelationFact :=
  ⟨component.ref.name, is_narrower_than, node_parent.source⟩

def component_property_relations : List ModelRelationFact :=
  component.properties.map fun name =>
    ⟨name, is_property_of, component.ref.name⟩
```
