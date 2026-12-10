## Summary

Graph Scope Axis Manifest

## Meaning

Graph Scope distinguishes Model declarations from Structure instances.
A Relation endpoint may admit either scope or both.

## Formal Manifest

```lean
def graph_scope : AxisManifest where
  name := "Graph Scope"
  axes := { requirement := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list ["Model", "Structure"])

def graph_scope_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ graph_scope.name, is_narrower_than, axis_parent.source⟩
```
