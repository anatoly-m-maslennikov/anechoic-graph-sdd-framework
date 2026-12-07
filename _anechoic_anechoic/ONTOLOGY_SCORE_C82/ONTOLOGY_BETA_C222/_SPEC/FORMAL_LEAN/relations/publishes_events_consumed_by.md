# PUBLISHES_EVENTS_CONSUMED_BY

## Meaning

Relate a publishing Package to a consuming Package.
Their evidence binds the same event type and channel.

## Formal Manifest

```lean
def publishes_events_consumed_by : Relation where
  name := "PUBLISHES_EVENTS_CONSUMED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4876"
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check publishes_events_consumed_by).isNone
```
