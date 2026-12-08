# Component Manifest

## Meaning

Boundaries, Contract, Solution, and Endpoints are direct Component Properties.
The Component ID selects the Active Spec Atom for each architecture section.
The Component Manifest carries Boundaries and Contract. The Solution Atom carries Solution.

## Formal Manifest

```lean
def component : Node where
  ref := ⟨"Component"⟩
  properties := ["Boundaries", "Contract", "Solution", "Endpoints"]
  authority := "SSOT"

def component_parent : ModelRelationFact :=
  ⟨component.ref.name, is_narrower_than, node_parent.source⟩

def component_property_relations : List ModelRelationFact :=
  component.properties.map fun name =>
    ⟨name, is_property_of, component.ref.name⟩
```

## Formal Validation

```lean
example : component_property_relations.map
    (fun fact => (fact.source, fact.relation.name, fact.target)) = [
    ("Boundaries", "IS_PROPERTY_OF", "Component"),
    ("Contract", "IS_PROPERTY_OF", "Component"),
    ("Solution", "IS_PROPERTY_OF", "Component"),
    ("Endpoints", "IS_PROPERTY_OF", "Component")
  ] := rfl
```
