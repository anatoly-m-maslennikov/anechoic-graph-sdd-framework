---
Atom Family: SPEC
Atom ID: AN-S-5506
Context:
  Template: property_pattern_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5506@1
  - AN-S-5506@2
State:
  Status: archived
  Version: 3
---

## Summary

Component Relation Property Pattern

## Meaning

Component Relations admits references to formal Spec sections and owned Endpoints.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5507
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5688
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5769
import Anechoic.Atoms.AN_S_5770
def component_relation_pattern : PropertyPattern where
  owner := Component.relations.ref
  names := [has_formal_spec.name, has_endpoints.name]
```
