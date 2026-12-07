# HAS_API_CALLER

## Meaning

Reverse the source and target of `CALLS_API_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_api_caller := counterpart_relation "HAS_API_CALLER" calls_api_of
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_api_caller.source).isNone

theorem has_api_caller_reverses_endpoint_pairs :
    has_api_caller.source.endpoints =
      calls_api_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_api_caller_reverses_calls_api_of (facts : RelationFacts) (source target : String) :
    (match has_api_caller.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts calls_api_of.name target source := Iff.rfl
```
