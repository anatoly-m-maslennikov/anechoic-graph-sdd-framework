# Meta Axis Manifest

## Meaning

A Meta Axis classifies other Axes.
It is narrower than Axis.

## Formal Manifest

```lean
def meta_axis : Manifest where
  name := "Meta Axis"
  parent := axis_parent.source
  parent_relation := is_narrower_than
  axes := { authority := "SSOT", ontology_level := "Model" }
```

## Formal Validation

```lean
#guard (manifest_validation.check meta_axis).isNone

theorem meta_axis_has_model_parent :
    meta_axis.parent = axis_parent.source ∧
    meta_axis.parent_relation.name = is_narrower_than.name ∧
    meta_axis.axes.ontology_level = "Model" := ⟨rfl, rfl, rfl⟩
```
