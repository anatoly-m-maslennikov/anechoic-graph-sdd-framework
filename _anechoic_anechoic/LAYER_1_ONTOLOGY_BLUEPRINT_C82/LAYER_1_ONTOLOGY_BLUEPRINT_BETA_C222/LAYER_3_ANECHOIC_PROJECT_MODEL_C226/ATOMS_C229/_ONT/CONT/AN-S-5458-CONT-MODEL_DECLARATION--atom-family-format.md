---
Atom Family: SPEC
Atom ID: AN-S-5458
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5458@5
  - AN-S-5458@4
  - AN-S-5458@3
  - AN-S-5458@2
  - AN-S-5458@1
State:
  Status: active
  Version: 6
---

## Summary

Atom Family Format

## Meaning

The format has one value per Atom family.
It maps family values to source markers.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
namespace Anechoic.Model

inductive AtomFamily where
  | spec | ticket | project_config
  deriving DecidableEq, Repr

def AtomFamily.marker : AtomFamily → String
  | .spec => "SPEC"
  | .ticket => "TKT"
  | .project_config => "PROJECT_CONFIG"

structure AtomFamilyBinding where
  node_ref : NodeRef
  family : AtomFamily

end Anechoic.Model
```
