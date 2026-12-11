---
Atom Family: SPEC
Atom ID: AN-S-5526
Concern:
  Subject: File
  Path: Carrier/Filesystem
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5526@4
  - AN-S-5526@1
  - AN-S-5526@2
  - AN-S-5526@3
State:
  Status: active
  Version: 5
---

## Summary

File Manifest

## Meaning

A File is an addressable unit of content in a Filesystem.
A File can carry the content of an Atom revision.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_manifest_filesystem_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def file_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/File", is_contained_by, "Carrier/Filesystem"⟩

end Anechoic.Model
```
