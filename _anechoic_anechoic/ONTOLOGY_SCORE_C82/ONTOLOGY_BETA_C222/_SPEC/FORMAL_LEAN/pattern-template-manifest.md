## Summary

Pattern Manifest Template

## Meaning

A Pattern names a set of reusable rules.
The rule type defines what the Pattern applies to.

## Formal Manifest

```lean
structure PatternManifest (Rule : Type) where
  name : String
  rules : List Rule
```
