## Summary

HAS_AXIS_VALUE

## Meaning

Assign an Axis value to an admitted Model entity.
Use a value declared by the applicable Axis.

## Formal Manifest

```lean
def has_axis_value : Relation where
  name := "HAS_AXIS_VALUE"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Actor", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Project Config", "Graph/Node//Artifact//SSOT//Recorded//Event Record"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis///Temporality/Continuant"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis///Temporality/Occurrent"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", "Graph/Node//Artifact//SSOT//Recorded//Event Record"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT"] } }
  ]
  definition := .ssot
  short_notations := [⟨.concern_path, ">|", .source_then_target⟩]
  axes := [("Functional", "no"), ("Transitive", "no")]

def has_axis_value_parent : ModelRelationFact :=
  relation_model_parent has_axis_value
```
