# IS_INSTANCE_OF

## Meaning

Relate an instance to the Model entity that defines it.
The target kind supplies the constraints for that instance.

## Formal Manifest

```lean
def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_instance_of).isNone
```
