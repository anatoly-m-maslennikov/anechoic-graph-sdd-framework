---
Atom Family: SPEC
Atom ID: AN-S-5767
Concern:
  Subject: HAS_AXIS_VALUE
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5767@1
  - AN-S-5767@2
State:
  Status: archived
  Version: 3
---

## Summary

HAS_AXIS_VALUE

## Meaning

Assign an Axis value to an admitted Model entity.
Use a value declared by the applicable Axis.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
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
