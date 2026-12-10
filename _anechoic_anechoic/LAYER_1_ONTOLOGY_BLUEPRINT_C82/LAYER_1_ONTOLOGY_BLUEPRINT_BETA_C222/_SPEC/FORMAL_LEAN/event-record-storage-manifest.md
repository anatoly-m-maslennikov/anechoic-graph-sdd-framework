## Summary

Event Record Storage Manifest

## Meaning

An Event Record is a Database Record in `events_records`.

## Formal Manifest

```lean
def event_record_storage : PatternManifest (NodeRef × String × String) where
  name := "Event Record storage"
  rules := [(event_record.ref, database_record_parent.source, "events_records")]
```
