# IS_COUNTERPART_OF

## Meaning

Declare a Relation's counterpart once, from the Derived Relation.
The counterpart can be SSOT or Derived.

## Formal Manifest

```lean
def is_counterpart_of : Relation where
  name := "IS_COUNTERPART_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Derived Relation"] }
      target := { level := .model_entities, allowed_types := ["Relation"] } }
  ]
  definition := .ssot
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_counterpart_of).isNone
```
