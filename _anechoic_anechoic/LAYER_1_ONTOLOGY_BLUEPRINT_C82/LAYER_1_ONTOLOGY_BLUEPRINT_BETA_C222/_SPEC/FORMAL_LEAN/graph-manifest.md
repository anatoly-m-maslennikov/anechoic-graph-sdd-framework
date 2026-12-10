## Summary

Graph Manifest

## Meaning

The Graph describes what exists and how it works.
Its direct parent is the Anechoic Canonical Model.

## Formal Manifest

```lean
structure Graph where
  name : String

def graph : Graph where
  name := "Graph"

def graph_parent : ModelRelationFact :=
  ⟨graph.name, is_contained_by, anechoic_model.address⟩
```
