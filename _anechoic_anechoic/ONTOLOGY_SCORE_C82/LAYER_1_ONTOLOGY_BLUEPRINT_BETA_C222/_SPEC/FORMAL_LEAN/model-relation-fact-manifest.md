## Summary

Model Relation Fact

## Meaning

A Model Relation fact binds two qualified declarations through a Relation.

## Formal Manifest

```lean
structure ModelRelationFact where
  source : String
  relation : Relation
  target : String
```
