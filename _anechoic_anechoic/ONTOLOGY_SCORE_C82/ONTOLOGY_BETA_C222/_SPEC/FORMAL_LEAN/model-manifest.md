# Model Manifest

## Meaning

The Model is the root of the ontology.
Its identity anchors the Graph's parent relation.

## Formal Manifest

```lean
structure Model where
  name : String

def model : Model where
  name := "Model"
```
