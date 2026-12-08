## Summary

CONSUMES_EVENTS_PUBLISHED_BY

## Meaning

Reverse the source and target of `PUBLISHES_EVENTS_CONSUMED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def consumes_events_published_by := counterpart_relation "CONSUMES_EVENTS_PUBLISHED_BY" publishes_events_consumed_by

def consumes_events_published_by_parent : ModelRelationFact :=
  relation_instance_parent consumes_events_published_by.source
```
