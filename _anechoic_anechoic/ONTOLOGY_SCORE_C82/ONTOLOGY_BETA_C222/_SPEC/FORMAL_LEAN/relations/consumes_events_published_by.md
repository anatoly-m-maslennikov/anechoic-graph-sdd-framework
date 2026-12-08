## Summary

CONSUMES_EVENTS_PUBLISHED_BY

## Meaning

`PUBLISHES_EVENTS_CONSUMED_BY <--> CONSUMES_EVENTS_PUBLISHED_BY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def consumes_events_published_by := counterpart_relation "CONSUMES_EVENTS_PUBLISHED_BY" publishes_events_consumed_by
```
