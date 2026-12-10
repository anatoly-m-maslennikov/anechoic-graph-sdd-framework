## Summary

Node Manifest

## Meaning

Graph contains Node.
A Node lists its direct Properties.

## Formal Manifest

```lean
structure NodeRef where
  name : String
  deriving DecidableEq

structure Node where
  ref : NodeRef
  properties : List String
  authority : String

def node_parent : ModelRelationFact :=
  ⟨"Graph/Node", is_contained_by, "Graph"⟩
```
