## Summary

is_downstream_layer_for

## Meaning

`is_upstream_layer_for <--> is_downstream_layer_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_downstream_layer_for := counterpart_relation "is_downstream_layer_for" is_upstream_layer_for
```
