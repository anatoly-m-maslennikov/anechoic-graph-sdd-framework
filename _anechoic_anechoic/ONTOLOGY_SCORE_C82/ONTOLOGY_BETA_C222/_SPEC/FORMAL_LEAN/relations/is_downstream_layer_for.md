## Summary

IS_DOWNSTREAM_LAYER_FOR

## Meaning

`IS_UPSTREAM_LAYER_FOR <--> IS_DOWNSTREAM_LAYER_FOR` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_downstream_layer_for := counterpart_relation "IS_DOWNSTREAM_LAYER_FOR" is_upstream_layer_for
```
