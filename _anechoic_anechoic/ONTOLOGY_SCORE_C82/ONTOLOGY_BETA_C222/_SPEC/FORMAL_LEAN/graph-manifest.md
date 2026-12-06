# Graph Manifest

## Meaning

The Graph belongs directly to the Model.
Its Manifest names the Graph and declares that parent relation.

## Formal Manifest

```lean
structure Graph where
  name : String

def graph_parent : ModelRelationFact :=
  ⟨"Graph", is_contained_by, model.name⟩
```
