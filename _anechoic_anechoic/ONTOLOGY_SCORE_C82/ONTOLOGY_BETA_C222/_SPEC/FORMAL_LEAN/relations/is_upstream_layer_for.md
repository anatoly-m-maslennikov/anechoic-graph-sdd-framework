# IS_UPSTREAM_LAYER_FOR

## Meaning

Relate a Package to a higher-layer sibling in the same ordered group.
Derive the edge from the declared layer order.

## Formal Manifest

```lean
def is_upstream_layer_for : Relation where
  name := "IS_UPSTREAM_LAYER_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4866"
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_upstream_layer_for).isNone
```
