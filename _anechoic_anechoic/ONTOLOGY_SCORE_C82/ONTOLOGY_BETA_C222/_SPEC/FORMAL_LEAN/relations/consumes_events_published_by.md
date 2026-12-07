# CONSUMES_EVENTS_PUBLISHED_BY

## Meaning

Reverse the source and target of `PUBLISHES_EVENTS_CONSUMED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def consumes_events_published_by := counterpart_relation "CONSUMES_EVENTS_PUBLISHED_BY" publishes_events_consumed_by
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check consumes_events_published_by.source).isNone

theorem consumes_events_published_by_reverses_endpoint_pairs :
    consumes_events_published_by.source.endpoints =
      publishes_events_consumed_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem consumes_events_published_by_reverses_publishes_events_consumed_by (facts : RelationFacts) (source target : String) :
    (match consumes_events_published_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts publishes_events_consumed_by.name target source := Iff.rfl
```
