# Graph Scope Axis Manifest

## Meaning

Graph Scope distinguishes Model declarations from Structure instances.
A Relation endpoint may admit either scope or both.

## Formal Manifest

```lean
def graph_scope : AxisManifest where
  name := "Graph Scope"
  axes := { requirement := .mandatory, authority := .ssot }
  format := String
  rule := some (.closed_list ["Model", "Structure"])

def graph_scope_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ graph_scope.name, is_narrower_than, axis_parent.source⟩
```

## Formal Validation

```lean
#guard (axis_manifest_validation.check graph_scope).isNone

theorem graph_scope_closed_values : graph_scope.value.rule = some (.closed_list ["Model", "Structure"]) := rfl
```

```lean
theorem graph_scope_assignment_presence : ¬ (axis_assignment_validation graph_scope).check none := by
  change AxisRequirement.mandatory ≠ AxisRequirement.optional
  decide
```
