# IS_CHILD_OF

## Meaning

Relate a Component or Package to its immediate parent.
Parent and child belong to the same declared type.

## Formal Manifest

```lean
def is_child_of : Relation where
  name := "IS_CHILD_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec", other_count := some ⟨0, some 0⟩ }
  ]
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_child_of).isNone
```
