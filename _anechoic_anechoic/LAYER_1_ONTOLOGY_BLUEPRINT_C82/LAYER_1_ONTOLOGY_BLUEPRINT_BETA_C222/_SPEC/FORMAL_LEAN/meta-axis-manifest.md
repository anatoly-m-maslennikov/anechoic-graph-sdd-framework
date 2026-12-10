## Summary

Meta Axis Manifest

## Meaning

A Meta Axis classifies other Axes.
It is a narrower kind of Axis.

## Formal Manifest

```lean
def meta_axis : Manifest where
  name := "Meta Axis"
  parent := axis.parent_fact.source
  parent_relation := is_narrower_than
  axes := { authority := "SSOT", ontology_level := "Model" }
```
