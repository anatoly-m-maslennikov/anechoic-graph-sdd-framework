## Summary

Meta Axis Manifest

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
