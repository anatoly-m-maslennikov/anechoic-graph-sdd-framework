## Summary

publishes_events_consumed_by

## Meaning

Relate a publishing Package to a consuming Package.
Their evidence binds the same event type and channel.

## Formal Manifest

```lean
def publishes_events_consumed_by : Relation where
  name := "publishes_events_consumed_by"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4876"

def publishes_events_consumed_by_parent : ModelRelationFact :=
  relation_instance_parent publishes_events_consumed_by
```
