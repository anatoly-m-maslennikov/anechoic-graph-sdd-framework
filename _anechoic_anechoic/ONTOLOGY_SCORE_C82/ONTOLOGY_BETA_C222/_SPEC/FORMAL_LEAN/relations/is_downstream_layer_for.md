## Summary

IS_DOWNSTREAM_LAYER_FOR

## Meaning

Reverse the source and target of `IS_UPSTREAM_LAYER_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_downstream_layer_for := counterpart_relation "IS_DOWNSTREAM_LAYER_FOR" is_upstream_layer_for
```
