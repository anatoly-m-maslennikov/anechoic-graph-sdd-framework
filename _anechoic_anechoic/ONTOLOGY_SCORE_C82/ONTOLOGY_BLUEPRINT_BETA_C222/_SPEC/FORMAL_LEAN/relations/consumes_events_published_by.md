## Summary

consumes_events_published_by

## Meaning

`publishes_events_consumed_by <--> consumes_events_published_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def consumes_events_published_by := counterpart_relation "consumes_events_published_by" publishes_events_consumed_by
```
