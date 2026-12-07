# Graph Manifest

## Meaning

The Graph describes what exists and how it works.
Its direct parent is the Anechoic Model.

## Formal Manifest

```lean
structure Graph where
  name : String
```

```lean
def graph : Graph where
  name := "Graph"

def graph_parent : ModelRelationFact :=
  ⟨graph.name, is_contained_by, anechoic_model.address⟩
```

## Formal Validation

```lean
theorem graph_parent_is_direct :
    (graph_parent.relation.name, graph_parent.target) =
    (is_contained_by.name, anechoic_model.address) := rfl
```

```lean
def graph_manifest_validation : Validation .model Graph where
  check := fun graph =>
    Validation.require (!graph.name.trimAscii.isEmpty) "Graph name must not be blank"
```
