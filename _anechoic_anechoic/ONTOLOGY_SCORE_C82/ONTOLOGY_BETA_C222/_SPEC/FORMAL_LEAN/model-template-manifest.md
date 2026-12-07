# Model Template Manifest

## Meaning

A Model declares a name and a stable Model address.
Its branches refer to that address.

## Formal Manifest

```lean
structure Model where
  name : String
  address : String
```

## Formal Validation

```lean
def model_manifest_validation : Validation .model Model where
  check := fun model =>
    Validation.require (!model.name.trimAscii.isEmpty && !model.address.trimAscii.isEmpty)
      "Model name and address must not be blank"
```
