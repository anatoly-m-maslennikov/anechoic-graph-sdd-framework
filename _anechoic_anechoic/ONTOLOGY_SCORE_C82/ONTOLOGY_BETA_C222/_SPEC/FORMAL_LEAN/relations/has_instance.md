# HAS_INSTANCE

## Meaning

Reverse the source and target of `IS_INSTANCE_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_instance := counterpart_relation "HAS_INSTANCE" is_instance_of
  (short_notations := [⟨.canonical, "$", .source_then_target⟩])
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_instance.source).isNone

theorem has_instance_reverses_endpoint_pairs :
    has_instance.source.endpoints =
      is_instance_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_instance_reverses_is_instance_of (facts : RelationFacts) (source target : String) :
    (match has_instance.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_instance_of.name target source := Iff.rfl
```
