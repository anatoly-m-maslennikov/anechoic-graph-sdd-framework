# IS_DOWNSTREAM_LAYER_FOR

## Meaning

Reverse the source and target of `IS_UPSTREAM_LAYER_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_downstream_layer_for := counterpart_relation "IS_DOWNSTREAM_LAYER_FOR" is_upstream_layer_for
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_downstream_layer_for.source).isNone

theorem is_downstream_layer_for_reverses_endpoint_pairs :
    is_downstream_layer_for.source.endpoints =
      is_upstream_layer_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_downstream_layer_for_reverses_is_upstream_layer_for (facts : RelationFacts) (source target : String) :
    (match is_downstream_layer_for.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_upstream_layer_for.name target source := Iff.rfl
```
