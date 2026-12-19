---
Atom Family: SPEC
Atom ID: AN-S-5528
Concern:
  Subject: Folder
  Path: Carrier/Filesystem
  Relation: IS_CONTAINED_BY
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5528@4
  - AN-S-5528@1
  - AN-S-5528@2
  - AN-S-5528@3
State:
  Status: active
  Version: 5
---

## Summary

Folder Declaration

## Meaning

A Folder groups entries in a Filesystem.
It gives those entries a common path.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_declaration_filesystem_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def folder_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/Folder", is_contained_by, "Carrier/Filesystem"⟩

end Anechoic.Model
```
